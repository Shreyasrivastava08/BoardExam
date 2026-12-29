"""Multimodal diagram extraction pipeline for Physics and Biology figures."""

from content_pipeline.vision.diagram_extractor import (
    DiagramExtractionResult,
    DiagramExtractor,
    extract_diagram,
)

__all__ = ["DiagramExtractionResult", "DiagramExtractor", "extract_diagram"]
