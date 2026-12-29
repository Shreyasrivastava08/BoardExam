"""Pydantic loader for UPMSP Class 12 exam blueprints and global policy."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import yaml
from pydantic import BaseModel, Field

from rag_backend import DEFAULT_BLUEPRINTS_PATH


class ExamPolicy(BaseModel):
    total_minutes: int = 195
    reading_minutes: int = 15
    writing_minutes: int = 180
    negative_marking: float = 0.0
    default_difficulty_ratios: Dict[str, float] = Field(
        default_factory=lambda: {"easy": 0.30, "medium": 0.50, "hard": 0.20}
    )
    difficulty_tolerance: float = 0.15


class SectionBlueprint(BaseModel):
    code: str
    title: str
    question_type: str
    count: int
    marks_each: int
    internal_or: bool = False

    @property
    def total_marks(self) -> int:
        return self.count * self.marks_each

    @property
    def required_questions(self) -> int:
        return self.count * (2 if self.internal_or else 1)


class SubjectBlueprint(BaseModel):
    code: str
    name: str
    total_marks: int
    practical_marks: int = 0
    blueprint_mode: str = "official_70"
    sections: List[SectionBlueprint]


class BlueprintRegistry(BaseModel):
    policy: ExamPolicy
    subjects: Dict[str, SubjectBlueprint]

    def get_subject(self, subject_id: str) -> SubjectBlueprint:
        if subject_id in self.subjects:
            return self.subjects[subject_id]
        lower = subject_id.lower()
        for key, bp in self.subjects.items():
            if lower in (key.lower(), bp.code.lower(), bp.name.lower()):
                return bp
        raise KeyError(f"Unknown blueprint subject: {subject_id}")


SCALED_70_BLUEPRINTS_PATH = DEFAULT_BLUEPRINTS_PATH.parent / "blueprints_70_scaled.yaml"


def load_blueprints(path: Path | None = None) -> BlueprintRegistry:
    src = path or DEFAULT_BLUEPRINTS_PATH
    data = yaml.safe_load(src.read_text(encoding="utf-8"))
    return BlueprintRegistry.model_validate(data)


def load_scaled_70_blueprints() -> BlueprintRegistry:
    """Load unified 70-mark blueprints (official_70 for Sci, scaled_70_practice for others)."""
    return load_blueprints(SCALED_70_BLUEPRINTS_PATH)
