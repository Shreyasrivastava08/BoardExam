"""LaTeX-aware OCR adapter and sanitizer utilities for UPMSP exam papers."""

from content_pipeline.ocr.latex_sanitizer import sanitize_latex
from content_pipeline.ocr.ocr_provider import (
    FallbackOCRProvider,
    OCRProvider,
    OCRResult,
    get_ocr_provider,
)

__all__ = [
    "FallbackOCRProvider",
    "OCRProvider",
    "OCRResult",
    "get_ocr_provider",
    "sanitize_latex",
]
