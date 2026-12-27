"""Bilingual (eng+hin) PDF OCR extractor using pdf2image and pytesseract."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List


def extract_pdf_text_ocr(
    pdf_path: Path,
    dpi: int = 250,
    lang: str = "eng+hin",
    max_pages: int | None = None,
) -> Dict[str, object]:
    """Convert PDF pages to images and extract bilingual text via Tesseract OCR."""
    from pdf2image import convert_from_path
    import pytesseract

    kwargs = {"dpi": dpi}
    if max_pages is not None:
        kwargs["last_page"] = max_pages
    images = convert_from_path(str(pdf_path), **kwargs)
    pages: List[Dict[str, object]] = []
    for idx, image in enumerate(images, start=1):
        text = pytesseract.image_to_string(image, lang=lang)
        pages.append({"page": idx, "text": text})
    full_text = "\n\n".join(str(p["text"]) for p in pages)
    return {
        "file": pdf_path.name,
        "page_count": len(pages),
        "lang": lang,
        "pages": pages,
        "text": full_text,
    }
