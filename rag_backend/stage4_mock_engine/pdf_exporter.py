"""Printable bilingual (English + Hindi) PDF mock paper exporter via WeasyPrint."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from rag_backend.stage4_mock_engine.schemas import MockPaper

DEFAULT_MOCK_PDF_DIR = Path("/tmp/mock_pdfs")
TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"


def render_mock_html(paper: MockPaper) -> str:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    return env.get_template("mock_paper.html").render(paper=paper)


def export_mock_pdf(paper: MockPaper, output_dir: Path | None = None) -> Path:
    """Render HTML template with Noto Devanagari fonts into a printable PDF."""
    from weasyprint import HTML

    target_dir = output_dir or DEFAULT_MOCK_PDF_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"{paper.paper_id}.pdf"
    html_str = render_mock_html(paper)
    HTML(string=html_str, base_url=str(TEMPLATE_DIR)).write_pdf(str(out_path))
    return out_path
