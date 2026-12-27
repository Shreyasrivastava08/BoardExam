"""Typed loader for all 6 UP Board Class 12 subjects."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUBJECTS_YAML = Path(__file__).resolve().parent / "subjects.yaml"

_ALIASES = {"math": "maths", "mathematics": "maths", "general_hindi": "hindi"}


@dataclass(frozen=True)
class SubjectConfig:
    slug: str
    code: str
    display_name: str
    max_marks: int
    duration: str
    language_mode: str  # "bilingual" | "en" | "hi"
    units: dict[str, int]

    @property
    def raw_dir(self) -> Path:
        return PROJECT_ROOT / "data" / "raw_pdfs" / self.slug

    @property
    def unit_names(self) -> tuple[str, ...]:
        return tuple(self.units.keys())


def load_subjects() -> dict[str, SubjectConfig]:
    data = yaml.safe_load(SUBJECTS_YAML.read_text(encoding="utf-8"))
    return {slug: SubjectConfig(**cfg) for slug, cfg in data.items()}


def normalize_slug(raw: str) -> str:
    key = raw.strip().lower()
    return _ALIASES.get(key, key)


def get_subject(raw_slug: str) -> SubjectConfig:
    subjects = load_subjects()
    slug = normalize_slug(raw_slug)
    if slug not in subjects:
        raise SystemExit(f"Unknown subject '{raw_slug}'. Valid: {', '.join(subjects)}, all")
    return subjects[slug]


def resolve_subject_slugs(raw_arg: str) -> list[str]:
    subjects = load_subjects()
    key = normalize_slug(raw_arg)
    if key == "all":
        return list(subjects.keys())
    if key not in subjects:
        raise SystemExit(f"Unknown subject '{raw_arg}'. Valid: {', '.join(subjects)}, all")
    return [key]
