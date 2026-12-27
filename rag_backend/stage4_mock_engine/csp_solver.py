"""Backtracking CSP solver with forward checking & MRV for UPMSP mock papers."""

from __future__ import annotations

import uuid
from collections import Counter
from typing import Dict, List, Optional, Set, Tuple

from rag_backend.config.blueprints import BlueprintRegistry, SectionBlueprint
from rag_backend.stage4_mock_engine.schemas import MockPaper, MockSection, OrSlot, Question


class InsufficientPoolError(ValueError):
    """Raised when the unsolved question pool cannot satisfy a UPMSP blueprint."""


def _slot_targets(bp_sections: List[SectionBlueprint]) -> List[Tuple[SectionBlueprint, int]]:
    return [(sec, sec.required_questions) for sec in bp_sections]


def _compute_difficulty_bounds(
    total_slots: int, ratios: Dict[str, float], tolerance: float
) -> Tuple[Dict[str, int], Dict[str, int]]:
    norm = {k.capitalize(): v for k, v in ratios.items()}
    mins, maxs = {}, {}
    for lvl in ("Easy", "Medium", "Hard"):
        r = norm.get(lvl, 0.0)
        mins[lvl] = max(0, int((r - tolerance) * total_slots))
        maxs[lvl] = min(total_slots, int((r + tolerance) * total_slots + 0.999))
    return mins, maxs


def _filter_pool(
    pool: List[Question], solved_ids: Set[str], allow_synthetic: bool
) -> List[Question]:
    blocked_clusters = {q.cluster_id for q in pool if q.id in solved_ids}
    return [
        q for q in pool
        if q.id not in solved_ids
        and q.cluster_id not in blocked_clusters
        and (allow_synthetic or not q.is_synthetic)
    ]


def solve_mock_paper(
    subject_id: str,
    pool: List[Question],
    blueprints: BlueprintRegistry,
    solved_question_ids: List[str] | None = None,
    difficulty_ratios: Dict[str, float] | None = None,
    tolerance: float = 0.15,
    allow_synthetic_fill: bool = True,
) -> MockPaper:
    """Assemble a zero-repeat UPMSP mock paper satisfying blueprint & ratio constraints."""
    bp = blueprints.get_subject(subject_id)
    policy = blueprints.policy
    ratios = difficulty_ratios or policy.default_difficulty_ratios
    available = _filter_pool(pool, set(solved_question_ids or []), allow_synthetic_fill)
    targets = _slot_targets(bp.sections)
    total_slots = sum(count for _, count in targets)
    mins, maxs = _compute_difficulty_bounds(total_slots, ratios, tolerance)

    slot_domains: List[Tuple[SectionBlueprint, List[Question]]] = []
    for sec, req in targets:
        domain = [q for q in available if q.question_type == sec.question_type and q.marks == sec.marks_each]
        if len(domain) < req:
            raise InsufficientPoolError(
                f"Section {sec.code} ({sec.question_type}, {sec.marks_each}m) needs {req} unique questions, "
                f"found {len(domain)} after filtering solved IDs."
            )
        slot_domains.append((sec, domain))

    # MRV: order most-constrained sections first
    indexed_slots = sorted(
        enumerate(slot_domains), key=lambda pair: len(pair[1][1]) - pair[1][0].required_questions
    )
    chosen_by_sec: Dict[int, List[Question]] = {}
    used_clusters: Set[str] = set()
    diff_counts: Counter[str] = Counter()
    unit_counts: Counter[str] = Counter()

    def backtrack(pos: int, remaining_total: int) -> bool:
        if pos == len(indexed_slots):
            return all(diff_counts[lvl] >= mins[lvl] for lvl in ("Easy", "Medium", "Hard"))
        sec_idx, (sec, domain) = indexed_slots[pos]
        need = sec.required_questions
        # Forward checking: ensure enough unused clusters remain for this section
        fresh = [q for q in domain if q.cluster_id not in used_clusters]
        if len(fresh) < need:
            return False
        # Order candidates to balance difficulty ratios and unit coverage
        ranked = sorted(
            fresh,
            key=lambda q: (
                diff_counts[q.difficulty] >= maxs.get(q.difficulty, total_slots),
                diff_counts[q.difficulty] - mins.get(q.difficulty, 0),
                unit_counts[q.unit],
            ),
        )
        picked: List[Question] = []

        def pick_for_section(start: int) -> bool:
            if len(picked) == need:
                chosen_by_sec[sec_idx] = list(picked)
                if backtrack(pos + 1, remaining_total - need):
                    return True
                chosen_by_sec.pop(sec_idx, None)
                return False
            for idx in range(start, len(ranked)):
                cand = ranked[idx]
                if cand.cluster_id in used_clusters:
                    continue
                if diff_counts[cand.difficulty] + 1 > maxs.get(cand.difficulty, total_slots):
                    continue
                used_clusters.add(cand.cluster_id)
                diff_counts[cand.difficulty] += 1
                unit_counts[cand.unit] += 1
                picked.append(cand)
                if pick_for_section(idx + 1):
                    return True
                picked.pop()
                unit_counts[cand.unit] -= 1
                diff_counts[cand.difficulty] -= 1
                used_clusters.remove(cand.cluster_id)
            return False

        return pick_for_section(0)

    if not backtrack(0, total_slots):
        raise InsufficientPoolError(
            f"Unable to satisfy difficulty bounds {mins}..{maxs} for {subject_id}. Try increasing tolerance."
        )

    sections: List[MockSection] = []
    for sec_idx, sec in enumerate(bp.sections):
        qs = chosen_by_sec[sec_idx]
        if sec.internal_or:
            or_slots = [
                OrSlot(slot_number=i + 1, marks=sec.marks_each, primary=qs[2 * i], alternative=qs[2 * i + 1])
                for i in range(sec.count)
            ]
            sections.append(MockSection(
                code=sec.code, title=sec.title, question_type=sec.question_type,
                marks_per_question=sec.marks_each, total_marks=sec.total_marks, or_slots=or_slots,
            ))
        else:
            sections.append(MockSection(
                code=sec.code, title=sec.title, question_type=sec.question_type,
                marks_per_question=sec.marks_each, total_marks=sec.total_marks, questions=qs,
            ))

    return MockPaper(
        paper_id=f"mock-{subject_id}-{uuid.uuid4().hex[:8]}",
        subject=subject_id,
        total_marks=bp.total_marks,
        total_minutes=policy.total_minutes,
        reading_minutes=policy.reading_minutes,
        writing_minutes=policy.writing_minutes,
        negative_marking=policy.negative_marking,
        sections=sections,
        difficulty_summary=dict(diff_counts),
        unit_coverage=dict(unit_counts),
    )
