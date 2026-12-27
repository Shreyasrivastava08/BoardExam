"""Stage 2: Chapter, Bloom's Taxonomy, and difficulty tagger."""

from backend.stage2_classify.schema import (
    PHYSICS_CHAPTERS,
    ExtractedQuestion,
    PageExtraction,
    build_extraction_prompt,
)
from backend.stage2_classify.syllabus import is_chapter_in_syllabus

__all__ = [
    "PHYSICS_CHAPTERS",
    "ExtractedQuestion",
    "PageExtraction",
    "build_extraction_prompt",
    "is_chapter_in_syllabus",
]
