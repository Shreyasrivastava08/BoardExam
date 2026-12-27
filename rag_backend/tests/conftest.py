"""Shared fixtures producing balanced mock pools for UPMSP blueprint tests."""

from __future__ import annotations

from typing import List

import pytest

from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage4_mock_engine.schemas import Question

DIFF_CYCLE = ["Easy", "Easy", "Easy", "Medium", "Medium", "Medium", "Medium", "Medium", "Hard", "Hard"]


@pytest.fixture
def physics_pool() -> List[Question]:
    bp = load_blueprints().get_subject("151-Physics")
    units = ["Electrostatics", "Current Electricity", "Optics", "Magnetism", "Modern Physics"]
    pool: List[Question] = []
    idx = 0
    for sec in bp.sections:
        for j in range(sec.required_questions + 4):
            idx += 1
            pool.append(Question(
                id=f"phy-{sec.code}-{j:02d}",
                cluster_id=f"cls-phy-{sec.code}-{j:02d}",
                subject="151-Physics",
                text=f"Physics {sec.code} question {j}",
                marks=sec.marks_each,
                unit=units[idx % len(units)],
                question_type=sec.question_type,
                bloom_level="Understand",
                difficulty=DIFF_CYCLE[idx % len(DIFF_CYCLE)],
            ))
    return pool


@pytest.fixture
def math_pool() -> List[Question]:
    bp = load_blueprints().get_subject("131-Math")
    units = ["Relations", "Algebra", "Calculus", "Vectors", "Probability"]
    pool: List[Question] = []
    idx = 0
    for sec in bp.sections:
        for j in range(sec.required_questions + 4):
            idx += 1
            pool.append(Question(
                id=f"math-{sec.code}-{j:02d}",
                cluster_id=f"cls-math-{sec.code}-{j:02d}",
                subject="131-Math",
                text=f"Math {sec.code} question {j}",
                marks=sec.marks_each,
                unit=units[idx % len(units)],
                question_type=sec.question_type,
                bloom_level="Apply",
                difficulty=DIFF_CYCLE[idx % len(DIFF_CYCLE)],
            ))
    return pool
