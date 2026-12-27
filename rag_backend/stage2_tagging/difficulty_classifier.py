"""Difficulty classifier combining marks, Bloom's level, and multi-part complexity."""

from __future__ import annotations

from typing import Dict, Tuple

BLOOM_WEIGHT: Dict[str, int] = {
    "Remember": 0,
    "Understand": 1,
    "Apply": 2,
    "Analyze": 2,
    "Evaluate": 3,
    "Create": 3,
}


def classify_difficulty(
    marks: int,
    bloom_level: str,
    sub_part_count: int = 0,
    has_or: bool = False,
) -> Tuple[str, float]:
    """Assign Easy, Medium, or Hard with a transparent heuristic confidence score."""
    score = BLOOM_WEIGHT.get(bloom_level, 1)
    if marks >= 5:
        score += 2
    elif marks >= 3:
        score += 1
    if sub_part_count >= 2:
        score += 1
    if has_or:
        score += 0.5

    if score <= 1.5:
        return "Easy", 0.78
    if score <= 3.5:
        return "Medium", 0.74
    return "Hard", 0.80
