"""Optional-safe step-marking rubric helper (zero fake English templates)."""

from __future__ import annotations

from typing import Any, Dict, List


def _allocate_marks(total_marks: int, n_steps: int) -> List[int]:
    """Split integer total_marks across n_steps so sum == total_marks strictly."""
    if total_marks <= 0 or n_steps <= 0:
        return []
    base, rem = divmod(total_marks, n_steps)
    # Put remainder on later steps (derivation/conclusion usually carries slightly more weight).
    alloc = [base] * n_steps
    for i in range(rem):
        alloc[-(i + 1)] += 1
    return alloc


def build_step_marking(question: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Build [{'step': str, 'marks': int}] summing strictly to question['marks'].

    Uses only authentic existing solution_steps; returns [] if none exist or marks <= 0.
    """
    existing = question.get("step_marking")
    total_marks = int(question.get("marks") or 0)
    if total_marks <= 0:
        return []

    if isinstance(existing, list) and existing:
        if all(isinstance(s, dict) and "step" in s and "marks" in s for s in existing):
            if sum(int(s["marks"]) for s in existing) == total_marks:
                return [{"step": str(s["step"]), "marks": int(s["marks"])} for s in existing]

    steps = [str(s).strip() for s in (question.get("solution_steps") or []) if str(s).strip()]
    if not steps:
        return []

    # Never emit more zero-mark steps than total_marks.
    if len(steps) > total_marks:
        head = steps[: total_marks - 1]
        tail = " ".join(steps[total_marks - 1 :])
        selected = [*head, tail] if total_marks > 1 else [" ".join(steps)]
    else:
        selected = steps

    alloc = _allocate_marks(total_marks, len(selected))
    return [{"step": text, "marks": m} for text, m in zip(selected, alloc)]
