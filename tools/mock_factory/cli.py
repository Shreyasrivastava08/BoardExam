"""Zero-flag CLI for the Multi-Subject UPMSP Class 12 RAG Mock Factory."""

from __future__ import annotations

import argparse
import sys
from typing import Dict, List

from tools.mock_factory.batch_assembler import assemble_subject_mocks
from tools.mock_factory.config import ALL_SUBJECT_IDS, load_subject_blueprints
from tools.mock_factory.corpus_builder import build_subject_corpus, load_subject_corpus
from tools.mock_factory.exporters import ensure_minimum_study_pack_sizes, export_all_mocks
from tools.mock_factory.validator import validate_all


def _print_report() -> int:
    ok, rows, errors = validate_all()
    print(f"{'Subject':<16} {'Mocks':>5} {'Marks':>5} {'Overlap%':>9} {'HiPct':>6} {'Tpl':>4} {'MCQs':>5} {'Cards':>6} {'Desc':>5} {'Miss':>5} {'NonHi':>5}")
    print("-" * 82)
    for r in rows:
        print(
            f"{r['subject']:<16} {r['mocks']:>5} {r['marks']:>5} {r['overlap_pct']:>8.1f}% "
            f"{r['hi_pct']:>5.1f}% {r['tpl']:>4} {r['mcqs']:>5} {r['cards']:>6} {r['desc']:>5} {r['missing']:>5} {r['non_hindi']:>5}"
        )
    if errors:
        print("\nERRORS:")
        for e in errors[:20]:
            print(" -", e)
        return 1
    print("\nVALIDATION PASSED: 0 missing, 0 template hits, strict Hindi ratio OK.")
    return 0


def _run_generate(subjects: List[str], mocks_per_subject: int) -> int:
    bps = load_subject_blueprints()
    ensure_minimum_study_pack_sizes()
    mocks_by_subject: Dict[str, List[dict]] = {}
    for sid in subjects:
        build_subject_corpus(sid)
        corpus = load_subject_corpus(sid)
        mocks_by_subject[sid] = assemble_subject_mocks(sid, bps[sid], corpus, mocks_per_subject=mocks_per_subject)
        print(f"BUILT {sid}: corpus={len(corpus)}, mocks={mocks_per_subject}, marks={bps[sid].total_marks}")
    export_all_mocks(mocks_by_subject)
    return _print_report()


def main(argv: List[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if not raw:
        raw = ["generate", "--subjects", "all", "--mocks-per-subject", "5"]
    p = argparse.ArgumentParser(prog="tools.mock_factory.cli")
    sub = p.add_subparsers(dest="command", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--subjects", default="all")
    g.add_argument("--mocks-per-subject", type=int, default=5)
    sub.add_parser("validate")
    sub.add_parser("report")
    args = p.parse_args(raw)

    if args.command in ("validate", "report"):
        return _print_report()
    targets = ALL_SUBJECT_IDS if args.subjects == "all" else [s.strip() for s in args.subjects.split(",")]
    return _run_generate(targets, max(1, args.mocks_per_subject))


if __name__ == "__main__":
    raise SystemExit(main())
