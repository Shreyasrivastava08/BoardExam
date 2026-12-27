"""Cloud CLI orchestrating Stages 1 -> 4, SymPy verification, and dual PDF/JSON export."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from content_pipeline.config.registry import load_registry
from rag_backend import DEFAULT_PROCESSED_DIR, DEFAULT_TMP_PDF_DIR
from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage1_ingestion.noise_filter import clean_exam_text
from rag_backend.stage1_ingestion.ocr_extractor import extract_pdf_text_ocr
from rag_backend.stage1_ingestion.question_segmenter import QuestionSegmenter
from rag_backend.stage2_tagging.bloom_classifier import classify_bloom
from rag_backend.stage2_tagging.difficulty_classifier import classify_difficulty
from rag_backend.stage2_tagging.unit_classifier import tag_units
from rag_backend.stage3_dedup_gapfill.deduplicator import cluster_duplicates, write_high_probability_report
from rag_backend.stage3_dedup_gapfill.embedder import MultilingualEmbedder
from rag_backend.stage3_dedup_gapfill.gap_filler import find_unit_gaps, generate_synthetic_questions
from rag_backend.stage4_mock_engine.csp_solver import InsufficientPoolError, solve_mock_paper
from rag_backend.stage4_mock_engine.exporter import export_subject_mocks, verification_scorecard
from rag_backend.stage4_mock_engine.pdf_exporter import export_mock_pdf
from rag_backend.stage4_mock_engine.schemas import MockPaper, Question
from rag_backend.stage4_mock_engine.solution_generator import generate_and_verify_answer_key


def _attach_answer_keys(paper: MockPaper) -> None:
    for sec in paper.sections:
        for q in sec.questions:
            if q.answer_key is None:
                q.answer_key = generate_and_verify_answer_key(q)
        for slot in sec.or_slots:
            if slot.primary.answer_key is None:
                slot.primary.answer_key = generate_and_verify_answer_key(slot.primary)
            if slot.alternative.answer_key is None:
                slot.alternative.answer_key = generate_and_verify_answer_key(slot.alternative)


def run_subject(subject_id: str, run_gap_fill: bool, offline_mocks: int) -> Dict[str, Any]:
    reg, bps = load_registry(), load_blueprints()
    subj = reg.get_subject(subject_id)
    unit_titles = [u.title for u in subj.units]
    raw_dir = DEFAULT_TMP_PDF_DIR / subj.id
    segmenter = QuestionSegmenter()
    raw_qs: List[Dict[str, Any]] = []
    ocr_pages = 0
    if raw_dir.exists():
        for pdf in sorted(raw_dir.rglob("*.pdf")):
            extracted = extract_pdf_text_ocr(pdf)
            ocr_pages += int(extracted["page_count"])
            cleaned = clean_exam_text(str(extracted["text"]))
            for idx, q in enumerate(segmenter.segment(cleaned), start=1):
                q["id"] = f"{subj.code}-{pdf.stem}-{idx:03d}"
                q["subject"] = subj.id
                q["question_type"] = "mcq" if q["marks"] == 1 else ("long" if q["marks"] >= 5 else "short_2")
                raw_qs.append(q)
    tagged = tag_units(raw_qs, unit_titles)
    for q in tagged:
        bloom, _ = classify_bloom(q["text"])
        diff, _ = classify_difficulty(q["marks"], bloom, len(q.get("sub_parts", [])), q.get("has_or", False))
        q["bloom_level"], q["difficulty"] = bloom, diff
    clusters: List[Dict[str, Any]] = []
    clustered = tagged
    if tagged:
        clustered, clusters = cluster_duplicates(tagged, MultilingualEmbedder().encode([q["text"] for q in tagged]))
    if run_gap_fill:
        for unit, needed in find_unit_gaps(clustered, unit_titles).items():
            clustered.extend(generate_synthetic_questions(subj.id, unit, needed))
    proc_dir = DEFAULT_PROCESSED_DIR / subj.id
    proc_dir.mkdir(parents=True, exist_ok=True)
    (proc_dir / "question_bank.json").write_text(json.dumps(clustered, indent=2, ensure_ascii=False), encoding="utf-8")
    write_high_probability_report(subj.id, clusters, proc_dir / "high_probability_2027.json")
    pool = [Question.model_validate(q) for q in clustered]
    mocks, solved = [], []
    for _ in range(offline_mocks):
        try:
            paper = solve_mock_paper(subj.id, pool, bps, solved_question_ids=solved)
            _attach_answer_keys(paper)
            mocks.append(paper)
            try:
                export_mock_pdf(paper)
            except Exception:
                pass
            for s in paper.sections:
                solved.extend(q.id for q in s.questions)
                for slot in s.or_slots:
                    solved.extend([slot.primary.id, slot.alternative.id])
        except InsufficientPoolError:
            break
    export_subject_mocks(subj.id, mocks, rankings=clusters[:100])
    sc = verification_scorecard(mocks)
    return {"subject": subj.id, "ocr_pages": ocr_pages, "questions": len(clustered), "clusters": len(clusters), "mocks": len(mocks), **sc}


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="rag_backend.cli")
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run-all")
    r.add_argument("--subject", default="all")
    r.add_argument("--run-gap-fill", action="store_true")
    r.add_argument("--generate-offline-mocks", type=int, default=3)
    args = p.parse_args(argv)
    reg = load_registry()
    targets = reg.subjects if args.subject == "all" else [reg.get_subject(args.subject)]
    results = [run_subject(s.id, args.run_gap_fill, args.generate_offline_mocks) for s in targets]
    lines = [
        "### Phase 2 RAG & Verification Scorecard", "",
        "| Subject | OCR Pages | Questions | Clusters | Mocks | Verified | Needs Review | N/A |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in results:
        lines.append(
            f"| `{row['subject']}` | {row['ocr_pages']} | {row['questions']} | {row['clusters']} | "
            f"{row['mocks']} | {row['verified']} | {row['needs_review']} | {row['not_applicable']} |"
        )
    summary = "\n".join(lines) + "\n"
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8").write(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
