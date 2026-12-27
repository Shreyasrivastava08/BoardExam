"""CLI entry point for Stage 0: fetch, verify, and optionally sync UP Board PDFs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_subject, resolve_subject_slugs
from backend.stage0_fetch import (
    FetchManifest, fetch_direct_portal, fetch_with_browser,
    generate_mock_pdf, sync_subject_notebook, verify_pdf_readable,
)

SOURCES_YAML = PROJECT_ROOT / "backend" / "stage0_fetch" / "sources.yaml"


def _fetch_one(slug: str, mock: bool, sync_notebook: bool, cfg: dict, manifest: FetchManifest) -> None:
    sub = get_subject(slug)
    code_key = sub.code.split("/")[0]
    raw_dir = sub.raw_dir
    syllabus_dir = PROJECT_ROOT / "data" / "syllabus"
    tier1 = cfg["tier1_official"]
    collected: list[Path] = []

    if mock:
        mock_pdf = generate_mock_pdf(raw_dir, subject=slug, subject_code=code_key)
        ok, note = verify_pdf_readable(mock_pdf)
        manifest.record(f"local://mock/{mock_pdf.name}", mock_pdf, "Tier3_Mock", slug, ok, note)
        collected.append(mock_pdf)
        print(f"[MOCK] Generated & verified: {mock_pdf.name}")
    else:
        syl_pdf = tier1.get("syllabus_pdfs", {}).get(slug)
        if syl_pdf:
            collected += fetch_direct_portal(syl_pdf, syllabus_dir, slug, code_key, manifest, "UPMSP_Syllabus_PDF", max_files=1)
        for label, url in (("UPMSP_ModelPaper", tier1["model_paper_url"]), ("UPMSP_Syllabus", tier1["syllabus_url"])):
            collected += fetch_direct_portal(url, syllabus_dir, slug, code_key, manifest, label, max_files=5, keyword=code_key)
        for src in cfg.get("tier2_pyq_sources", []):
            url = src.get("urls", {}).get(slug) or src.get("urls", {}).get("math" if slug == "maths" else slug)
            if not url:
                continue
            if src["kind"] == "direct":
                collected += fetch_direct_portal(url, raw_dir, slug, code_key, manifest, src["name"], max_files=7)
            elif src["kind"] == "browser":
                collected += fetch_with_browser(url, raw_dir, slug, code_key, manifest, src.get("download_selectors", []), src["name"])

    ready = sorted(raw_dir.glob("*.pdf"))
    print(f"[{sub.display_name}] Verified PYQs: {len(ready)} (in {raw_dir})")
    if sync_notebook:
        print(f"  NotebookLM sync: {sync_subject_notebook(slug, collected + ready)} source(s) uploaded")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 0 UP Board paper fetcher")
    parser.add_argument("--subject", default="physics", help="Subject slug or 'all'")
    parser.add_argument("--mock", action="store_true", help="Generate Tier 3 bilingual mock PDF")
    parser.add_argument("--sync-notebook", action="store_true", help="Sync PDFs to NotebookLM")
    args = parser.parse_args()
    cfg = yaml.safe_load(SOURCES_YAML.read_text(encoding="utf-8"))
    manifest = FetchManifest()
    for slug in resolve_subject_slugs(args.subject):
        _fetch_one(slug, args.mock, args.sync_notebook, cfg, manifest)
    print("\nNext step: python backend/run_phase1.py --subject", args.subject)


if __name__ == "__main__":
    main()
