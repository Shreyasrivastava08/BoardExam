"""Unified cloud CLI for the UPMSP Class 12 GitHub Actions NotebookLM Pipeline."""

from __future__ import annotations

import argparse
import asyncio
import json
from typing import List

from content_pipeline import DEFAULT_STATE_DIR
from content_pipeline.bundlers.pack_bundler import bundle_mobile_packs
from content_pipeline.collectors.upmsp_fetcher import fetch_all_sources
from content_pipeline.config.registry import load_registry
from content_pipeline.notebook.auth import open_client_from_env
from content_pipeline.notebook.notebook_manager import load_notebook_map, sync_all_notebooks
from content_pipeline.notebook.source_uploader import upload_subject_sources
from content_pipeline.notebook.study_exporter import VALID_ARTIFACT_TYPES, export_subject_artifacts
from content_pipeline.notebook.unit_analyzer import analyze_unit
from content_pipeline.validators.pdf_validator import format_markdown_summary, validate_workspace, write_step_summary


def _subject_arg(value: str | None) -> str | None:
    return None if not value or value.lower() == "all" else value


def _cmd_sync(args: argparse.Namespace) -> None:
    reg = load_registry()
    subj_filter = _subject_arg(args.subject)
    if args.dry_run:
        res = asyncio.run(sync_all_notebooks(None, subject_id=subj_filter, registry=reg, dry_run=True))
        print(json.dumps(res, indent=2))
        return

    async def _run() -> dict:
        async with await open_client_from_env() as client:
            res = await sync_all_notebooks(client, subject_id=subj_filter, registry=reg)
            if args.upload:
                for subj in reg.filter_subjects(subj_filter):
                    nb_id = res[subj.id]["notebook_id"]
                    await upload_subject_sources(client, subj, nb_id, limit=args.limit)
            return res

    print(json.dumps(asyncio.run(_run()), indent=2))


def _cmd_analyze_export(args: argparse.Namespace) -> None:
    reg = load_registry()
    subj = reg.get_subject(args.subject)
    nb_id = load_notebook_map(DEFAULT_STATE_DIR)[subj.id]["notebook_id"]
    types = [t.strip() for t in args.types.split(",") if t.strip()]

    async def _run() -> dict:
        async with await open_client_from_env() as client:
            if args.unit:
                unit = reg.get_unit(subj, int(args.unit))
                await analyze_unit(client, subj, unit, nb_id)
            return await export_subject_artifacts(
                client, subj, nb_id, types, limit=args.limit, unit_key=str(args.unit or "all")
            )

    print(json.dumps(asyncio.run(_run()), indent=2))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="content_pipeline.cli")
    sub = p.add_subparsers(dest="command", required=True)
    fv = sub.add_parser("fetch-validate")
    fv.add_argument("--subject", default="all")
    fv.add_argument("--no-auto-discover", action="store_true")
    s = sub.add_parser("sync-notebooks")
    s.add_argument("--subject", default="all")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--upload", action="store_true")
    s.add_argument("--limit", type=int)
    ae = sub.add_parser("analyze-export")
    ae.add_argument("--subject", required=True)
    ae.add_argument("--unit", default="")
    ae.add_argument("--types", default=",".join(VALID_ARTIFACT_TYPES))
    ae.add_argument("--limit", type=int, default=2)
    b = sub.add_parser("bundle-mobile")
    b.add_argument("--subject", default="all")
    return p


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "fetch-validate":
        sf = _subject_arg(args.subject)
        fetch_all_sources(subject_id=sf, auto_discover=not args.no_auto_discover)
        report = validate_workspace(subject_id=sf)
        write_step_summary(report)
        print(format_markdown_summary(report))
    elif args.command == "sync-notebooks":
        _cmd_sync(args)
    elif args.command == "analyze-export":
        _cmd_analyze_export(args)
    elif args.command == "bundle-mobile":
        manifest = bundle_mobile_packs(subject_id=_subject_arg(args.subject))
        print(f"Bundled {len(manifest['subjects'])} subject pack(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
