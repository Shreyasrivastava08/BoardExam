"""Offline-ready per-subject bundle and subjects_index.json exporter."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from backend.config.subjects import get_subject
from backend.db.models import QuestionCluster
from backend.stage4_assembly.assembler import AssembledPaper
from backend.stage4_assembly.blueprint import get_blueprint


def _serialize_question(c: QuestionCluster) -> dict:
    return {
        "id": c.id, "chapter": c.chapter, "marks": c.marks, "question_type": c.question_type,
        "bloom_level": c.bloom_level, "difficulty": c.difficulty,
        "probability_score": c.probability_score, "probability_tier": c.probability_tier,
        "repeat_count": c.repeat_count,
        "years_asked": [int(y) for y in c.years_asked.split(",") if y.strip().isdigit()],
        "text_en": c.representative_en, "text_hi": c.representative_hi, "is_synthetic": c.is_synthetic,
    }


def export_mobile_bundle(
    clusters: Sequence[QuestionCluster],
    paper: AssembledPaper,
    total_papers: int,
    out_path: Path,
    subject: str = "physics",
) -> tuple[Path, dict]:
    """Write data/output/bundles/{slug}.json and return (path, index_entry)."""
    cfg = get_subject(subject)
    sections = get_blueprint(cfg.slug)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ranked = sorted(clusters, key=lambda c: (c.probability_score, c.repeat_count), reverse=True)

    counts = {"High": 0, "Medium": 0, "Low": 0}
    high_by_unit: dict[str, int] = {}
    for c in ranked:
        counts[c.probability_tier] = counts.get(c.probability_tier, 0) + 1
        if c.probability_tier == "High":
            high_by_unit[c.chapter] = high_by_unit.get(c.chapter, 0) + 1

    mock_sections = [
        {"code": spec.code, "title": spec.title, "total_marks": spec.total_marks,
         "questions": [
             {"question_no": f"{spec.code}.{idx}", "marks": s.marks,
              "cluster_id": s.primary.id if s.primary else None,
              "or_cluster_id": s.alternative.id if s.alternative else None, "status": s.note}
             for idx, s in enumerate(paper.sections.get(spec.code, []), start=1)
         ]}
        for spec in sections
    ]

    generated_at = datetime.now(timezone.utc).isoformat()
    bundle = {
        "metadata": {
            "slug": cfg.slug, "code": cfg.code, "subject": cfg.slug.title(),
            "display_name": cfg.display_name, "target_year": 2027,
            "max_marks": cfg.max_marks, "duration": cfg.duration,
            "language_mode": cfg.language_mode, "generated_at": generated_at,
            "total_papers_analyzed": total_papers,
        },
        "chapters": [
            {"name": name, "weightage": wt, "high_prob_count": high_by_unit.get(name, 0)}
            for name, wt in cfg.units.items()
        ],
        "questions": [_serialize_question(c) for c in ranked],
        "mock_paper_2027": {
            "duration": cfg.duration, "total_marks": cfg.max_marks,
            "sections": mock_sections, "warnings": paper.warnings,
        },
    }
    out_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")

    index_entry = {
        "slug": cfg.slug, "code": cfg.code, "display_name": cfg.display_name, "max_marks": cfg.max_marks,
        "duration": cfg.duration, "language_mode": cfg.language_mode, "total_papers_analyzed": total_papers,
        "total_questions": len(ranked), "high_count": counts["High"], "medium_count": counts["Medium"],
        "low_count": counts["Low"], "bundle_file": f"bundles/{cfg.slug}.json", "generated_at": generated_at,
    }
    return out_path, index_entry


def export_subjects_index(entries: list[dict], index_path: Path) -> Path:
    """Merge/write data/output/subjects_index.json across processed subjects."""
    existing: dict[str, dict] = {}
    if index_path.exists():
        data = json.loads(index_path.read_text(encoding="utf-8"))
        for row in data.get("subjects", []):
            existing[row["slug"]] = row
    for entry in entries:
        existing[entry["slug"]] = entry
    index_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"target_year": 2027, "subjects": list(existing.values())}
    index_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return index_path
