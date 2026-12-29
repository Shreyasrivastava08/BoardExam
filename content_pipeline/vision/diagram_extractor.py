"""VLM adapter interface for extracting structured metadata from figure crops."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

VALID_DIAGRAM_TYPES = {
    "circuit", "ray_diagram", "physics_plot", "labeled_bio", "chemical_structure", "unknown",
}


@dataclass
class DiagramExtractionResult:
    """Structured schema returned for each extracted exam diagram."""

    diagram_type: str
    labels: List[str] = field(default_factory=list)
    equations_shown: List[str] = field(default_factory=list)
    asset_path: str = ""
    skipped: bool = False
    reason: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DiagramExtractor:
    """Multimodal VLM adapter with graceful skip when no VLM key is configured."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash") -> None:
        self.api_key = (
            api_key
            if api_key is not None
            else (os.environ.get("VLM_API_KEY") or os.environ.get("GEMINI_API_KEY") or "").strip()
        )
        self.model = model

    def extract(self, image_path: str | Path, subject: str = "151-Physics") -> Dict[str, Any]:
        """Extract diagram_type, labels, equations_shown, and asset_path as JSON dict."""
        path = str(Path(image_path))
        if not self.api_key:
            logger.info("Skipping VLM diagram extraction for %s: no VLM/GEMINI API key configured.", path)
            return DiagramExtractionResult(
                diagram_type="unknown",
                labels=[],
                equations_shown=[],
                asset_path=path,
                skipped=True,
                reason="no_vlm_key_configured",
            ).to_dict()

        if not Path(path).exists():
            logger.warning("Diagram crop not found: %s", path)
            return DiagramExtractionResult(
                diagram_type="unknown",
                labels=[],
                equations_shown=[],
                asset_path=path,
                skipped=True,
                reason="asset_not_found",
            ).to_dict()

        try:
            from google import genai
            from google.genai import types

            mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
            img_bytes = Path(path).read_bytes()
            prompt = (
                f"Analyze this UPMSP Class 12 {subject} diagram crop. Return ONLY JSON with keys: "
                "diagram_type (circuit|ray_diagram|physics_plot|labeled_bio|chemical_structure|unknown), "
                "labels (list of strings), equations_shown (list of LaTeX/text strings)."
            )
            resp = genai.Client(api_key=self.api_key).models.generate_content(
                model=self.model,
                contents=[types.Part.from_bytes(data=img_bytes, mime_type=mime), prompt],
            )
            parsed = json.loads((resp.text or "{}").strip().strip("`").removeprefix("json").strip())
            dtype = str(parsed.get("diagram_type", "unknown"))
            return DiagramExtractionResult(
                diagram_type=dtype if dtype in VALID_DIAGRAM_TYPES else "unknown",
                labels=[str(x) for x in parsed.get("labels", [])],
                equations_shown=[str(x) for x in parsed.get("equations_shown", [])],
                asset_path=path,
            ).to_dict()
        except Exception as exc:
            logger.warning("VLM diagram extraction failed for %s: %s", path, exc)
            return DiagramExtractionResult(
                diagram_type="unknown",
                labels=[],
                equations_shown=[],
                asset_path=path,
                skipped=True,
                reason=f"vlm_error: {exc}",
            ).to_dict()


def extract_diagram(image_path: str | Path, subject: str = "151-Physics") -> Dict[str, Any]:
    """Module-level helper for single diagram extraction."""
    return DiagramExtractor().extract(image_path, subject=subject)
