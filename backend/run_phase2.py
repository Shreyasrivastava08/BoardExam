"""CLI entry point for Phase 2: cluster, score, optional gap-fill, and export."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import delete, select

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_subject, resolve_subject_slugs
from backend.db import Paper, Question, QuestionCluster, get_session, init_db
from backend.stage3_scoring import (
    cluster_question_texts, export_clusters,
    find_underrepresented_units, generate_gap_questions, score_cluster,
)


def _run_subject(slug: str, fill_gaps: bool, threshold: float) -> None:
    cfg = get_subject(slug)
    subj_title = cfg.slug.title()

    with get_session() as session:
        rows = session.execute(
            select(Question, Paper).join(Paper, Question.paper_id == Paper.id)
            .where(Paper.subject.ilike(slug))
        ).all()
        if not rows:
            print(f"[SKIP] No questions for {cfg.display_name}. Run run_phase1.py --subject {slug}")
            return

        groups = cluster_question_texts([(q.text_en or q.text_hi).strip() for q, _ in rows], threshold=threshold)
        max_freq = max((len(g) for g in groups), default=1)
        session.execute(delete(QuestionCluster).where(QuestionCluster.subject.ilike(slug)))
        session.flush()

        unit_counts: dict[str, int] = {}
        for idxs in groups:
            members = [rows[i] for i in idxs]
            rep_q = max(members, key=lambda pair: len(pair[0].text_en or pair[0].text_hi or ""))[0]
            years = sorted({p.year for _, p in members if p.year is not None})
            sets = sorted({p.set_code for _, p in members if p.set_code})
            score, tier = score_cluster(
                repeat_count=len(members), years=years, marks=rep_q.marks,
                chapter=rep_q.chapter, is_in_syllabus=any(q.is_in_syllabus for q, _ in members),
                max_freq=max_freq, unit_weightage=cfg.units,
            )
            cluster = QuestionCluster(
                subject=subj_title, chapter=rep_q.chapter, representative_en=rep_q.text_en,
                representative_hi=rep_q.text_hi, marks=rep_q.marks, question_type=rep_q.question_type,
                bloom_level=rep_q.bloom_level, difficulty=rep_q.difficulty, repeat_count=len(members),
                years_asked=",".join(map(str, years)), set_codes=",".join(sets),
                probability_score=score, probability_tier=tier, is_synthetic=False,
            )
            session.add(cluster)
            session.flush()
            for q, _ in members:
                q.cluster_id = cluster.id
            unit_counts[rep_q.chapter] = unit_counts.get(rep_q.chapter, 0) + 1

        if fill_gaps:
            for chapter, needed in find_underrepresented_units(unit_counts, subject=slug):
                print(f"[GAP] {slug}/{chapter}: generating {needed} draft question(s)...")
                for item in generate_gap_questions(chapter, needed, subject=slug):
                    session.add(QuestionCluster(subject=subj_title, repeat_count=0, is_synthetic=True, **item))

        session.flush()
        all_clusters = list(session.scalars(
            select(QuestionCluster).where(QuestionCluster.subject.ilike(slug))
            .order_by(QuestionCluster.probability_score.desc(), QuestionCluster.repeat_count.desc())
        ))
        csv_path, json_path = export_clusters(all_clusters, subject=slug)

    print(f"\n[{cfg.display_name}] CSV: {csv_path.name} | JSON: {json_path.name}")
    for rank, c in enumerate(all_clusters[:10], start=1):
        tag = "[SYN]" if c.is_synthetic else f"[x{c.repeat_count}]"
        preview = (c.representative_en or c.representative_hi).replace("\n", " ")[:70]
        print(f"  {rank:2d}. {c.probability_score:5.1f} ({c.probability_tier:6s}) {tag} [{c.chapter}] {preview}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 2: deduplicate, score, and export 2027 questions")
    parser.add_argument("--subject", default="physics", help="Subject slug or 'all'")
    parser.add_argument("--fill-gaps", action="store_true", help="Generate synthetic questions for weak units")
    parser.add_argument("--threshold", type=float, default=0.85, help="Cosine similarity threshold")
    args = parser.parse_args()
    init_db()
    for slug in resolve_subject_slugs(args.subject):
        _run_subject(slug, args.fill_gaps, args.threshold)


if __name__ == "__main__":
    main()
