"""ReportLab PDF exporter for predicted 2027 UP Board mock papers."""

from __future__ import annotations

import textwrap
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from backend.config.subjects import get_subject
from backend.stage4_assembly.assembler import AssembledPaper
from backend.stage4_assembly.blueprint import get_blueprint


def _pick_font() -> str:
    for path in (
        Path("C:/Windows/Fonts/Nirmala.ttf"),
        Path("C:/Windows/Fonts/mangal.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
    ):
        if path.exists():
            try:
                pdfmetrics.registerFont(TTFont("IndicFont", str(path)))
                return "IndicFont"
            except Exception:
                continue
    return "Helvetica"


def _draw_wrapped(c: canvas.Canvas, x: int, y: float, text: str, font: str, size: int = 9) -> float:
    c.setFont(font, size)
    for line in textwrap.wrap(text.replace("\n", " "), width=94) or [""]:
        if y < 55:
            c.showPage()
            y = A4[1] - 48
            c.setFont(font, size)
        c.drawString(x, y, line)
        y -= size + 4
    return y


def export_mock_paper_pdf(
    paper: AssembledPaper, out_path: Path, subject: str = "physics"
) -> Path:
    """Render Sections A-E and an Answer Key / analytics summary page to PDF."""
    cfg = get_subject(subject)
    sections = get_blueprint(cfg.slug)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    font = _pick_font()
    c = canvas.Canvas(str(out_path), pagesize=A4)
    y = A4[1] - 46

    c.setFont(font, 13)
    c.drawString(42, y, f"UP Board {cfg.display_name} - Predicted 2027 Mock Paper")
    y -= 18
    c.setFont(font, 9)
    c.drawString(42, y, f"Time: {cfg.duration}  |  Max Marks: {cfg.max_marks}  |  Negative Marking: None")
    y -= 24

    summary_rows: list[str] = []
    for spec in sections:
        if y < 95:
            c.showPage()
            y = A4[1] - 48
        c.setFont(font, 11)
        c.drawString(42, y, f"Section {spec.code}: {spec.title} ({spec.count} x {spec.marks_each} = {spec.total_marks}m)")
        y -= 16
        for idx, slot in enumerate(paper.sections.get(spec.code, []), start=1):
            if slot.primary is None:
                y = _draw_wrapped(c, 50, y, f"Q{spec.code}.{idx} [{slot.marks}m]: [Unfilled slot]", font)
                continue
            p = slot.primary
            y = _draw_wrapped(c, 50, y, f"Q{spec.code}.{idx} [{slot.marks}m]: {p.representative_en or p.representative_hi}", font)
            if p.representative_hi and p.representative_en:
                y = _draw_wrapped(c, 62, y, p.representative_hi, font, size=8)
            if slot.alternative:
                y = _draw_wrapped(c, 62, y, f"OR: {slot.alternative.representative_en or slot.alternative.representative_hi}", font)
            summary_rows.append(f"Q{spec.code}.{idx} | {p.chapter[:26]} | {p.bloom_level} | {p.difficulty} | {p.probability_score:.1f} ({p.probability_tier})")
            y -= 4
        y -= 10

    c.showPage()
    y = _draw_wrapped(c, 42, A4[1] - 48, "Answer Key Guide, Bloom Level & Probability Summary", font, size=12) - 8
    for row in summary_rows:
        y = _draw_wrapped(c, 42, y, row, font, size=8)
    for w in paper.warnings:
        y = _draw_wrapped(c, 48, y, f"- {w}", font, size=8)

    c.save()
    return out_path
