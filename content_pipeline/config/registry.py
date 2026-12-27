"""Pydantic models and loader for UPMSP Class 12 subject registry."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import yaml
from pydantic import BaseModel, Field

from content_pipeline import DEFAULT_CONFIG_PATH


class UnitConfig(BaseModel):
    number: int
    title: str
    marks: int


class SubjectConfig(BaseModel):
    id: str
    code: str
    name: str
    slug: str
    language: str = "bilingual"
    max_marks: int = 70
    set_prefix: str = ""
    units: List[UnitConfig] = Field(default_factory=list)


class LimitsConfig(BaseModel):
    max_file_mb: float = 200.0
    max_sources_per_notebook: int = 50


class OptionalUrlsConfig(BaseModel):
    base_url: str = "https://upmsp.edu.in"
    syllabus_page: str = "https://upmsp.edu.in/Syllabus.html"
    model_paper_page: str = "https://upmsp.edu.in/ModelPaper.html"
    downloads: Dict[str, Dict[str, str]] = Field(default_factory=dict)


class SubjectRegistry(BaseModel):
    version: str
    board: str
    class_level: int
    source_categories: List[str]
    paper_sets: List[str]
    limits: LimitsConfig = Field(default_factory=LimitsConfig)
    subjects: List[SubjectConfig]
    optional_urls: OptionalUrlsConfig = Field(default_factory=OptionalUrlsConfig)

    def get_subject(self, subject_id: str) -> SubjectConfig:
        target = subject_id.strip().lower()
        for subj in self.subjects:
            if target in (subj.id.lower(), subj.code.lower(), subj.slug.lower()):
                return subj
        valid = ", ".join(s.id for s in self.subjects)
        raise KeyError(f"Unknown subject '{subject_id}'. Valid options: {valid}")

    def filter_subjects(self, subject_id: str | None) -> List[SubjectConfig]:
        if not subject_id:
            return list(self.subjects)
        return [self.get_subject(subject_id)]

    def get_unit(self, subject: SubjectConfig, unit_number: int) -> UnitConfig:
        for unit in subject.units:
            if unit.number == unit_number:
                return unit
        raise KeyError(f"Unit {unit_number} not found in {subject.id}")


def load_registry(config_path: Path | None = None) -> SubjectRegistry:
    path = config_path or DEFAULT_CONFIG_PATH
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return SubjectRegistry.model_validate(data)
