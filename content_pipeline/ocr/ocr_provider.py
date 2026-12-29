"""Pluggable OCR provider interface with graceful offline fallback."""

from __future__ import annotations

import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional

from content_pipeline.ocr.latex_sanitizer import sanitize_latex

logger = logging.getLogger(__name__)


@dataclass
class OCRResult:
    """Structured output from an OCR provider."""

    text: str
    provider: str
    latex_sanitized: bool = True
    confidence: Optional[float] = None
    metadata: Dict[str, str] = field(default_factory=dict)


class OCRProvider(ABC):
    """Abstract interface for LaTeX-aware OCR engines."""

    name: str = "base"

    @abstractmethod
    def extract_text(self, image_path: str | Path) -> OCRResult:
        """Extract text (with LaTeX equations) from an image file."""


class FallbackOCRProvider(OCRProvider):
    """Graceful fallback when no external OCR package or API key is available."""

    name: str = "fallback"

    def __init__(self, reason: str = "No external OCR backend configured.") -> None:
        self.reason = reason

    def extract_text(self, image_path: str | Path) -> OCRResult:
        path = Path(image_path)
        logger.info("OCR fallback used for %s (%s)", path, self.reason)
        raw = ""
        if path.suffix.lower() in {".txt", ".md"} and path.exists():
            raw = path.read_text(encoding="utf-8", errors="replace")
        return OCRResult(
            text=sanitize_latex(raw),
            provider=self.name,
            latex_sanitized=True,
            confidence=0.0 if not raw else 1.0,
            metadata={"asset_path": str(path), "reason": self.reason},
        )


def _try_build_tesseract() -> Optional[OCRProvider]:
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
    except ImportError:
        return None

    class _TesseractOCRProvider(OCRProvider):
        name = "tesseract"

        def extract_text(self, image_path: str | Path) -> OCRResult:
            path = Path(image_path)
            raw = pytesseract.image_to_string(Image.open(path), lang="hin+eng")
            return OCRResult(
                text=sanitize_latex(raw),
                provider=self.name,
                latex_sanitized=True,
                metadata={"asset_path": str(path)},
            )

    return _TesseractOCRProvider()


def get_ocr_provider(preferred: Optional[str] = None) -> OCRProvider:
    """Return the requested OCR provider or fall back gracefully."""
    choice = (preferred or os.environ.get("OCR_PROVIDER", "auto")).strip().lower()
    if choice in {"auto", "tesseract"}:
        provider = _try_build_tesseract()
        if provider is not None:
            return provider
        if choice == "tesseract":
            return FallbackOCRProvider(reason="pytesseract/Pillow not installed.")
    if choice == "fallback":
        return FallbackOCRProvider(reason="Explicit fallback requested.")
    return FallbackOCRProvider(reason=f"Provider '{choice}' unavailable offline.")
