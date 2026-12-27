"""Multi-subject registry for UP Board Class 12."""

from backend.config.subjects import (
    SUBJECTS_YAML,
    SubjectConfig,
    get_subject,
    load_subjects,
    normalize_slug,
    resolve_subject_slugs,
)

__all__ = [
    "SUBJECTS_YAML",
    "SubjectConfig",
    "get_subject",
    "load_subjects",
    "normalize_slug",
    "resolve_subject_slugs",
]
