"""CLI entry point for Phase 1: DB init, PDF OCR, classification, and save."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_subject, resolve_subject_slugs
from backend.db import DB_PATH, init_db
from backend.stage1_ingest.pdf_renderer import DEFAULT_MAX_PAGES
from backend.stage1_ingest.pipeline import ingest_directory


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 1: PDF OCR & classification")
    parser.add_argument("--subject", default="physics", help="Subject slug or 'all'")
    parser.add_argument("--max-pages", type=int, default=DEFAULT_MAX_PAGES, help="Max pages per PDF (default: 12)")
    parser.add_argument("--dpi", type=int, default=200, help="Render DPI (default: 200)")
    args = parser.parse_args()

    init_db()
    print(f"Database ready: {DB_PATH}")
    total_p = total_s = total_q = 0
    for slug in resolve_subject_slugs(args.subject):
        cfg = get_subject(slug)
        print(f"\n=== [{cfg.display_name}] Scanning {cfg.raw_dir} ===")
        summary = ingest_directory(cfg.raw_dir, subject=slug, dpi=args.dpi, max_pages=args.max_pages)
        total_p += summary.processed_papers
        total_s += summary.skipped_papers
        total_q += summary.extracted_questions

    print("\n--- Phase 1 Summary ---")
    print(f"Papers processed:    {total_p}")
    print(f"Papers skipped:      {total_s}")
    print(f"Questions extracted: {total_q}")


if __name__ == "__main__":
    main()
