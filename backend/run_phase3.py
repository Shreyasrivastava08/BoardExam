"""CLI entry point for Phase 3: assemble mock papers, PDFs, bundles & subjects_index.json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import func, select

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_subject, resolve_subject_slugs
from backend.db import Paper, QuestionCluster, get_session, init_db
from backend.stage4_assembly import (
    assemble_mock_paper,
    export_mobile_bundle,
    export_mock_paper_pdf,
    export_subjects_index,
    get_blueprint,
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "output"


def _run_subject(slug: str) -> dict | None:
    cfg = get_subject(slug)
    sections = get_blueprint(slug)
    with get_session() as session:
        clusters = list(session.scalars(
            select(QuestionCluster).where(QuestionCluster.subject.ilike(slug))
            .order_by(QuestionCluster.probability_score.desc(), QuestionCluster.repeat_count.desc())
        ))
        total_papers = int(
            session.scalar(select(func.count(Paper.id)).where(Paper.subject.ilike(slug))) or 0
        )

    if not clusters:
        print(f"[SKIP] No QuestionCluster rows for {cfg.display_name}. Run run_phase2.py --subject {slug}")
        return None

    paper = assemble_mock_paper(clusters, sections=sections)
    pdf_path = export_mock_paper_pdf(paper, OUTPUT_DIR / f"{slug}_2027_mock_paper.pdf", subject=slug)
    bundle_path, index_entry = export_mobile_bundle(
        clusters, paper, total_papers, OUTPUT_DIR / "bundles" / f"{slug}.json", subject=slug
    )

    print(f"\n=== {cfg.display_name} ({cfg.max_marks}m) ===")
    print(f"PDF:    {pdf_path}\nBundle: {bundle_path}")
    print("Section | Target Qs | Filled Qs | Target Marks | Filled Marks | Status")
    t_total = f_total = 0
    for spec in sections:
        slots = paper.sections.get(spec.code, [])
        fq = sum(1 for s in slots if s.primary is not None)
        fm = fq * spec.marks_each
        t_total += spec.total_marks
        f_total += fm
        print(f"   {spec.code}    |    {spec.count:2d}     |    {fq:2d}     |      {spec.total_marks:2d}      |      {fm:2d}      | {slots[0].note if slots else 'unfilled'}")
    print(f" TOTAL  |           |           |      {t_total:2d}      |      {f_total:2d}      |")
    return index_entry


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 3: assemble 2027 mock papers & mobile bundles")
    parser.add_argument("--subject", default="physics", help="Subject slug or 'all'")
    args = parser.parse_args()
    init_db()
    entries = [e for slug in resolve_subject_slugs(args.subject) if (e := _run_subject(slug))]
    if entries:
        idx_path = export_subjects_index(entries, OUTPUT_DIR / "subjects_index.json")
        print(f"\nUpdated index: {idx_path}")


if __name__ == "__main__":
    main()
