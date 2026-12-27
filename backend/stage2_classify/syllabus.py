"""Subject-aware syllabus membership helper for UP Board Class 12."""

from __future__ import annotations

from backend.config.subjects import get_subject


def is_chapter_in_syllabus(chapter: str, subject: str = "physics") -> bool:
    """Return True if chapter matches the subject's 2026-27 UPMSP syllabus."""
    cfg = get_subject(subject)
    normalized = {name.lower() for name in cfg.unit_names}
    return chapter.strip().lower() in normalized
