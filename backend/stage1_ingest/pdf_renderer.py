"""PyMuPDF renderer converting UP Board PDF pages into 200 DPI PNG bytes."""

from __future__ import annotations

import re
from pathlib import Path

import pymupdf as fitz

DEFAULT_DPI = 200
DEFAULT_MAX_PAGES = 12


def list_pdf_files(pdf_dir: Path) -> list[Path]:
    """Return all PDF files inside pdf_dir sorted alphabetically."""
    if not pdf_dir.exists():
        return []
    return sorted(p for p in pdf_dir.glob("*.pdf") if p.is_file())


def parse_paper_metadata(pdf_path: Path) -> tuple[int | None, str | None]:
    """Infer (year, set_code) from '151_2025_346FS.pdf' or '2025_347JZ.pdf'."""
    stem = pdf_path.stem
    prefixed = re.match(
        r"^(?P<subject_code>\d{3})[_-](?P<year>20\d{2})[_-](?P<set>[A-Za-z0-9]+)$",
        stem,
    )
    if prefixed:
        return int(prefixed.group("year")), prefixed.group("set").upper()
    match = re.match(r"^(?P<year>20\d{2})[_-](?P<set>[A-Za-z0-9]+)$", stem)
    if match:
        return int(match.group("year")), match.group("set").upper()
    year_match = re.search(r"(20\d{2})", stem)
    year = int(year_match.group(1)) if year_match else None
    return year, stem


def render_pdf_to_png_bytes(
    pdf_path: Path,
    dpi: int = DEFAULT_DPI,
    max_pages: int | None = DEFAULT_MAX_PAGES,
) -> list[bytes]:
    """Render up to max_pages of a PDF file to PNG bytes at the given DPI."""
    matrix = fitz.Matrix(dpi / 72.0, dpi / 72.0)
    images: list[bytes] = []
    with fitz.open(pdf_path) as doc:
        limit = min(len(doc), max_pages) if max_pages else len(doc)
        for idx in range(limit):
            pixmap = doc[idx].get_pixmap(matrix=matrix, alpha=False)
            images.append(pixmap.tobytes("png"))
    return images
