"""End-to-end Phase 1 ingestion pipeline saving papers and questions to SQLite."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select

from backend.config.subjects import get_subject
from backend.db import Paper, Question, get_session
from backend.stage1_ingest.gemini_ocr import GeminiQuestionExtractor
from backend.stage1_ingest.pdf_renderer import (
    DEFAULT_MAX_PAGES,
    list_pdf_files,
    parse_paper_metadata,
    render_pdf_to_png_bytes,
)
from backend.stage2_classify.syllabus import is_chapter_in_syllabus


@dataclass
class IngestSummary:
    processed_papers: int = 0
    skipped_papers: int = 0
    extracted_questions: int = 0


def ingest_directory(
    pdf_dir: Path,
    subject: str = "physics",
    dpi: int = 200,
    max_pages: int | None = DEFAULT_MAX_PAGES,
) -> IngestSummary:
    """Process all unprocessed PDFs in pdf_dir and persist results to SQLite."""
    cfg = get_subject(subject)
    summary = IngestSummary()
    pdfs = list_pdf_files(pdf_dir)
    if not pdfs:
        return summary

    extractor: GeminiQuestionExtractor | None = None
    for pdf_path in pdfs:
        norm_path = str(pdf_path.resolve())
        with get_session() as session:
            exists = session.scalar(select(Paper.id).where(Paper.file_path == norm_path))
        if exists is not None:
            print(f"[SKIP] Already processed: {pdf_path.name}")
            summary.skipped_papers += 1
            continue

        if extractor is None:
            extractor = GeminiQuestionExtractor(subject=cfg.slug)

        print(f"[READ] {pdf_path.name} ({cfg.slug}, {dpi} DPI, max {max_pages or 'all'} pages)")
        pages = render_pdf_to_png_bytes(pdf_path, dpi=dpi, max_pages=max_pages)
        year, set_code = parse_paper_metadata(pdf_path)

        extracted_rows = []
        for idx, png_bytes in enumerate(pages, start=1):
            print(f"  - Page {idx}/{len(pages)}: OCR + classify via {extractor.model}...")
            extracted_rows.extend(extractor.extract_from_png(png_bytes).questions)

        with get_session() as session:
            paper = Paper(subject=cfg.slug.title(), year=year, set_code=set_code, file_path=norm_path)
            session.add(paper)
            session.flush()
            for item in extracted_rows:
                session.add(
                    Question(
                        paper_id=paper.id, question_no=item.question_no,
                        text_en=item.text_en, text_hi=item.text_hi, marks=item.marks,
                        chapter=item.chapter, bloom_level=item.bloom_level,
                        difficulty=item.difficulty, question_type=item.question_type,
                        is_in_syllabus=is_chapter_in_syllabus(item.chapter, cfg.slug),
                    )
                )

        summary.processed_papers += 1
        summary.extracted_questions += len(extracted_rows)
        print(f"[DONE] {pdf_path.name}: saved {len(extracted_rows)} questions.")
    return summary
