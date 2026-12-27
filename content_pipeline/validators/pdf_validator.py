"""Preflight PDF validator with $GITHUB_STEP_SUMMARY Markdown coverage report."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Set

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from content_pipeline import DEFAULT_STATE_DIR, DEFAULT_TMP_PDF_DIR
from content_pipeline.config.registry import SubjectRegistry, load_registry
from content_pipeline.utils.state_store import save_json, utc_now_iso

REPORT_FILE = "validation_report.json"
BYTES_PER_MB = 1024 * 1024
SET_RE = re.compile(r"set\d{3}(G[A-G])", re.IGNORECASE)
YEAR_RE = re.compile(r"(202[0-9])")


def inspect_pdf(
    pdf_path: Path, category: str, max_file_mb: float = 200.0, size_bytes_override: int | None = None
) -> Dict[str, Any]:
    size_bytes = size_bytes_override if size_bytes_override is not None else pdf_path.stat().st_size
    size_mb = round(size_bytes / BYTES_PER_MB, 3)
    issues: List[str] = []
    encrypted, zero_text, pages = False, False, 0
    if size_mb > max_file_mb:
        issues.append(f"exceeds_max_size_mb ({size_mb:.1f} > {max_file_mb:.0f})")
    try:
        reader = PdfReader(str(pdf_path))
        if reader.is_encrypted:
            encrypted = True
            issues.append("encrypted_or_copy_protected")
        else:
            pages = len(reader.pages)
            sample = "".join((p.extract_text() or "").strip() for p in reader.pages[:5])
            if pages == 0 or not sample:
                zero_text = True
                issues.append("zero_text_needs_ocr")
    except (PdfReadError, OSError, ValueError) as exc:
        issues.append(f"unreadable_pdf ({exc.__class__.__name__})")
    return {
        "path": str(pdf_path), "name": pdf_path.name, "category": category,
        "size_mb": size_mb, "pages": pages, "encrypted": encrypted,
        "zero_text": zero_text, "ok": len(issues) == 0, "issues": issues,
    }


def validate_workspace(
    raw_dir: Path | None = None, state_dir: Path | None = None,
    subject_id: str | None = None, registry: SubjectRegistry | None = None,
) -> Dict[str, Any]:
    reg = registry or load_registry()
    raw_root = raw_dir or DEFAULT_TMP_PDF_DIR
    out_dir = state_dir or DEFAULT_STATE_DIR
    max_mb, max_src = reg.limits.max_file_mb, reg.limits.max_sources_per_notebook
    expected_sets = set(reg.paper_sets)
    subjects_report: Dict[str, Any] = {}
    for subj in reg.filter_subjects(subject_id):
        subj_dir = raw_root / subj.id
        files: List[Dict[str, Any]] = []
        found_sets: Set[str] = set()
        found_years: Set[str] = set()
        if subj_dir.exists():
            for pdf in sorted(subj_dir.rglob("*.pdf")):
                rel = pdf.relative_to(subj_dir)
                cat = rel.parts[0] if len(rel.parts) > 1 else "uncategorized"
                info = inspect_pdf(pdf, cat, max_file_mb=max_mb)
                files.append(info)
                if m := SET_RE.search(pdf.name):
                    found_sets.add(m.group(1).upper())
                if y := YEAR_RE.search(pdf.name):
                    found_years.add(y.group(1))
        valid_count = sum(1 for f in files if f["ok"])
        subjects_report[subj.id] = {
            "count": len(files), "valid_count": valid_count,
            "rejected_count": len(files) - valid_count,
            "exceeds_source_limit": len(files) > max_src,
            "years_found": sorted(found_years),
            "missing_sets": sorted(expected_sets - found_sets),
            "files": files,
        }
    report = {
        "generated_at": utc_now_iso(), "max_file_mb": max_mb,
        "max_sources_per_notebook": max_src, "subjects": subjects_report,
    }
    save_json(out_dir / REPORT_FILE, report)
    return report


def format_markdown_summary(report: Dict[str, Any]) -> str:
    lines = [
        "### UPMSP PDF Preflight Coverage Summary",
        "",
        "| Subject | Total | Valid | Rejected | Years Found | Missing Sets | Status |",
        "| --- | ---: | ---: | ---: | --- | --- | --- |",
    ]
    for subj_id, info in report.get("subjects", {}).items():
        status = "EXCEEDS_50" if info["exceeds_source_limit"] else ("REVIEW" if info["rejected_count"] else "OK")
        years = ", ".join(info["years_found"]) or "none"
        missing = ", ".join(info["missing_sets"]) or "none"
        lines.append(
            f"| `{subj_id}` | {info['count']} | {info['valid_count']} | {info['rejected_count']} | {years} | {missing} | {status} |"
        )
    return "\n".join(lines) + "\n"


def write_step_summary(report: Dict[str, Any], summary_path: Path | None = None) -> None:
    target = summary_path or (Path(os.environ["GITHUB_STEP_SUMMARY"]) if os.environ.get("GITHUB_STEP_SUMMARY") else None)
    if target:
        with target.open("a", encoding="utf-8") as fh:
            fh.write(format_markdown_summary(report))
