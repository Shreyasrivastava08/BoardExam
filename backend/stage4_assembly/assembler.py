"""Constraint-satisfaction mock paper assembler with relaxation fallback."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from backend.db.models import QuestionCluster
from backend.stage4_assembly.blueprint import PHYSICS_SECTIONS, SectionSpec

_TIER_RANK = {"High": 0, "Medium": 1, "Low": 2}


@dataclass
class AssembledSlot:
    section: str
    marks: int
    primary: QuestionCluster | None
    alternative: QuestionCluster | None = None
    note: str = "exact"


@dataclass
class AssembledPaper:
    sections: dict[str, list[AssembledSlot]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _rank_key(c: QuestionCluster) -> tuple:
    return (_TIER_RANK.get(c.probability_tier, 3), -c.probability_score, -c.repeat_count)


def _backtrack(
    candidates: list[QuestionCluster], need: int, used_ids: set[int], unique_chapter: bool
) -> list[QuestionCluster] | None:
    chosen: list[QuestionCluster] = []
    used_chapters: set[str] = set()

    def solve(start: int) -> bool:
        if len(chosen) == need:
            return True
        if len(candidates) - start < need - len(chosen):  # Forward checking
            return False
        for idx in range(start, len(candidates)):
            cand = candidates[idx]
            if cand.id in used_ids or (unique_chapter and cand.chapter in used_chapters):
                continue
            chosen.append(cand); used_chapters.add(cand.chapter)
            if solve(idx + 1):
                return True
            chosen.pop(); used_chapters.discard(cand.chapter)
        return False

    return chosen if solve(0) else None


def _select_for_section(
    pool: Sequence[QuestionCluster], spec: SectionSpec, used_ids: set[int], warnings: list[str]
) -> list[AssembledSlot]:
    strict = sorted([c for c in pool if c.marks == spec.marks_each and c.question_type == spec.question_type], key=_rank_key)
    marks_only = sorted([c for c in pool if c.marks == spec.marks_each], key=_rank_key)
    any_pool = sorted(pool, key=_rank_key)
    picks, note = [], "relaxed:partial"
    for cand_list, uniq_ch, label in (
        (strict, True, "exact"), (strict, False, "relaxed:repeated_chapter"),
        (marks_only, True, "relaxed:question_type"), (marks_only, False, "relaxed:type+chapter"),
        (any_pool, False, "relaxed:any_available"),
    ):
        found = _backtrack(cand_list, spec.count, used_ids, uniq_ch)
        if found is not None:
            picks, note = found, label
            break
    else:
        picks = [c for c in any_pool if c.id not in used_ids][: spec.count]
    if note != "exact":
        warnings.append(f"Section {spec.code}: {len(picks)}/{spec.count} filled ({note}).")
    slots: list[AssembledSlot] = []
    for p in picks:
        used_ids.add(p.id)
        alt_cands = [c for c in (strict or marks_only or any_pool) if c.id not in used_ids] if spec.has_internal_or else []
        alt = alt_cands[0] if alt_cands else None
        if alt:
            used_ids.add(alt.id)
        elif spec.has_internal_or:
            warnings.append(f"Section {spec.code}: OR choice unfilled for cluster #{p.id}.")
        slots.append(AssembledSlot(spec.code, spec.marks_each, p, alt, note))
    slots.extend(AssembledSlot(spec.code, spec.marks_each, None, None, "unfilled") for _ in range(spec.count - len(slots)))
    return slots


def assemble_mock_paper(
    clusters: Sequence[QuestionCluster], sections: Sequence[SectionSpec] = PHYSICS_SECTIONS
) -> AssembledPaper:
    """Assemble a predicted 70-mark mock paper from ranked QuestionCluster rows."""
    pool = [c for c in clusters if c.probability_score > 0 or c.is_synthetic]
    used_ids: set[int] = set()
    paper = AssembledPaper()
    for spec in sections:
        paper.sections[spec.code] = _select_for_section(pool, spec, used_ids, paper.warnings)
    return paper
