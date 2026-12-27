"""Tier 3 offline fallback generating realistic UP Board Class 12 sample PDFs."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from backend.config.subjects import get_subject
from backend.stage0_fetch.sample_data import SAMPLE_BANKS


def _pick_font() -> str:
    for font_path in (
        Path("C:/Windows/Fonts/Nirmala.ttf"),
        Path("C:/Windows/Fonts/mangal.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
    ):
        if font_path.exists():
            try:
                pdfmetrics.registerFont(TTFont("IndicFont", str(font_path)))
                return "IndicFont"
            except Exception:
                continue
    return "Helvetica"


def generate_mock_pdf(
    dest_dir: Path,
    subject: str = "physics",
    subject_code: str | None = None,
    year: int = 2025,
    set_code: str = "SET01",
) -> Path:
    """Create a realistic sample PDF for any of the 6 UP Board Class 12 subjects."""
    cfg = get_subject(subject)
    code = (subject_code or cfg.code).split("/")[0]
    questions = SAMPLE_BANKS.get(cfg.slug, SAMPLE_BANKS["physics"])

    dest_dir.mkdir(parents=True, exist_ok=True)
    out_path = dest_dir / f"{code}_{year}_{set_code}.pdf"
    font = _pick_font()

    c = canvas.Canvas(str(out_path), pagesize=A4)
    _, height = A4
    y = height - 48

    c.setFont(font, 14)
    c.drawString(46, y, f"UP Board {cfg.display_name} (Sample) | {year} | {set_code}")
    y -= 20
    c.setFont(font, 10)
    c.drawString(46, y, f"Time: {cfg.duration} | Max Marks: {cfg.max_marks} | Offline Tier-3 Mock")
    y -= 28

    for qno, text_en, text_hi, marks in questions:
        if y < 90:
            c.showPage()
            y = height - 48
        c.setFont(font, 10)
        c.drawString(46, y, f"Q.{qno} [{marks} mark{'s' if marks > 1 else ''}]")
        y -= 15
        if text_en and cfg.language_mode in ("bilingual", "en"):
            c.drawString(58, y, text_en[:105])
            y -= 14
        if text_hi and cfg.language_mode in ("bilingual", "hi"):
            c.drawString(58, y, text_hi[:105])
            y -= 14
        y -= 12

    c.save()
    return out_path


def generate_mock_physics_pdf(
    dest_dir: Path, subject_code: str = "151", year: int = 2025, set_code: str = "SET01"
) -> Path:
    """Backward-compatible wrapper for generating a Physics mock PDF."""
    return generate_mock_pdf(dest_dir, subject="physics", subject_code=subject_code, year=year, set_code=set_code)
