"""Zero-flag resumable CLI for downloading and vision-solving all UPMSP paper sets."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List

from tools.paper_solver.config import CHECKPOINT_FILE, PaperSource, get_gemini_api_key, load_paper_sources
from tools.paper_solver.exporters import export_markdown_booklet, merge_into_study_pack
from tools.paper_solver.pdf_fetcher import fetch_paper_pdf
from tools.paper_solver.verifier import verify_batch
from tools.paper_solver.vision_solver import solve_pdf_with_vision


def _load_cp() -> Dict[str, Any]:
    return json.loads(CHECKPOINT_FILE.read_text(encoding="utf-8")) if CHECKPOINT_FILE.exists() else {"completed": {}}


def _save_cp(cp: Dict[str, Any]) -> None:
    CHECKPOINT_FILE.parent.mkdir(parents=True, exist_ok=True)
    CHECKPOINT_FILE.write_text(json.dumps(cp, indent=2), encoding="utf-8")


def _process_paper(paper: PaperSource, api_key: str, model: str, force: bool = False) -> Dict[str, Any]:
    cp = _load_cp()
    if not force and paper.key in cp["completed"]:
        print(f"SKIP (cached): {paper.subject} {paper.year} Set {paper.set_code}")
        return cp["completed"][paper.key]
    pdf_path = fetch_paper_pdf(paper)
    verified = verify_batch(solve_pdf_with_vision(pdf_path, paper, api_key=api_key, model=model))
    md_path = export_markdown_booklet(paper, verified)
    merge_into_study_pack(paper.subject, verified)
    disc = sum(1 for i in verified if i.get("answer_discrepancy"))
    rec = {"subject": paper.subject, "year": paper.year, "set_code": paper.set_code, "count": len(verified), "discrepancies": disc, "md": str(md_path)}
    cp["completed"][paper.key] = rec
    _save_cp(cp)
    print(f"SOLVED: {paper.subject} {paper.year} Set {paper.set_code} -> {len(verified)} Qs ({disc} discrepancies)")
    return rec


def _print_report() -> int:
    cp = _load_cp()
    done = cp.get("completed", {})
    if not done:
        print("No papers solved yet.")
        return 0
    for rec in done.values():
        print(f"{rec['subject']:<16} {rec['year']} Set {rec['set_code']:<8} Qs={rec['count']:>3} Discrepancies={rec['discrepancies']}")
    return 0


def main(argv: List[str] | None = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if not raw_args:
        raw_args = ["solve-all"]
    p = argparse.ArgumentParser(prog="tools.paper_solver.cli")
    sub = p.add_subparsers(dest="command", required=True)
    sa = sub.add_parser("solve-all")
    sa.add_argument("--subject", default="all")
    sa.add_argument("--model", default="gemini-2.5-flash")
    sa.add_argument("--force", action="store_true")
    so = sub.add_parser("solve-one")
    so.add_argument("--subject", required=True)
    so.add_argument("--set", dest="set_code", required=True)
    so.add_argument("--model", default="gemini-2.5-flash")
    so.add_argument("--force", action="store_true")
    sub.add_parser("report")
    args = p.parse_args(raw_args)

    if args.command == "report":
        return _print_report()
    api_key = get_gemini_api_key()
    if not api_key:
        print("ERROR: GEMINI_API_KEY is not set in .env or environment.")
        return 1
    if args.command == "solve-one":
        papers = load_paper_sources(args.subject, args.set_code)
        if not papers:
            print(f"No matching paper found for subject={args.subject} set={args.set_code}")
            return 1
        _process_paper(papers[0], api_key, args.model, force=args.force)
        return 0
    for paper in load_paper_sources(args.subject):
        try:
            _process_paper(paper, api_key, args.model, force=args.force)
        except Exception as exc:
            print(f"FAILED {paper.subject} {paper.year} {paper.set_code}: {exc}")
    return _print_report()


if __name__ == "__main__":
    raise SystemExit(main())
