"""2027 UP Board probability scoring engine (0-100 scale, multi-subject)."""

from __future__ import annotations

from backend.config.subjects import get_subject

UNIT_WEIGHTAGE: dict[str, int] = dict(get_subject("physics").units)


def classify_tier(score: float) -> str:
    """Assign High (>=70), Medium (40-69), or Low (<40) probability tier."""
    if score >= 70.0:
        return "High"
    if score >= 40.0:
        return "Medium"
    return "Low"


def _frequency_component(repeat_count: int, unique_years: int, max_freq: int) -> float:
    denom = max(max_freq, 1)
    freq_ratio = min(repeat_count / denom, 1.0)
    year_bonus = min(unique_years / 3.0, 1.0)
    return (0.7 * freq_ratio + 0.3 * year_bonus) * 40.0


def _recency_cyclic_component(years: list[int], target_year: int = 2027) -> float:
    if not years:
        return 10.0
    gap = max(target_year - max(years), 0)
    if gap in (2, 3):
        return 25.0
    if gap == 1:
        return 18.0
    if gap == 4:
        return 15.0
    return 10.0


def _marks_weight_component(
    marks: int | None,
    chapter: str,
    unit_weightage: dict[str, int] | None = None,
) -> float:
    weights = unit_weightage or UNIT_WEIGHTAGE
    max_unit = max(weights.values(), default=13)
    marks_ratio = min((marks or 1) / 5.0, 1.0)
    unit_ratio = min(weights.get(chapter, 6) / max(max_unit, 1), 1.0)
    return (0.55 * marks_ratio + 0.45 * unit_ratio) * 20.0


def score_cluster(
    *,
    repeat_count: int,
    years: list[int],
    marks: int | None,
    chapter: str,
    is_in_syllabus: bool,
    max_freq: int = 4,
    target_year: int = 2027,
    unit_weightage: dict[str, int] | None = None,
) -> tuple[float, str]:
    """Compute weighted (probability_score, probability_tier) for one cluster."""
    if not is_in_syllabus:
        return 0.0, "Low"

    freq_pts = _frequency_component(repeat_count, len(set(years)), max_freq)
    recency_pts = _recency_cyclic_component(years, target_year=target_year)
    marks_pts = _marks_weight_component(marks, chapter, unit_weightage)
    total = round(min(freq_pts + recency_pts + marks_pts + 15.0, 100.0), 2)
    return total, classify_tier(total)
