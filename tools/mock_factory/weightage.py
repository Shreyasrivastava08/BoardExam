"""Unit-weightage high-yield loader from content_pipeline/config/upmsp_blueprint_2026_27.yaml."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
BLUEPRINT_YAML = REPO_ROOT / "content_pipeline" / "config" / "upmsp_blueprint_2026_27.yaml"
DEFAULT_MARKS_POLICY_HI = "ऋणात्मक अंकन नहीं (0 Negative Marking)"


@lru_cache(maxsize=1)
def load_exam_blueprint(path: Path = BLUEPRINT_YAML) -> Dict[str, Any]:
    """Load the official 2026-27 UPMSP exam blueprint YAML."""
    if not path.exists():
        raise FileNotFoundError(f"UPMSP blueprint YAML not found: {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def get_subject_metadata(subject_id: str, path: Path = BLUEPRINT_YAML) -> Dict[str, Any]:
    """Return shift, zero-negative-marking policy, and high-yield unit metadata."""
    data = load_exam_blueprint(path)
    subj = (data.get("subjects") or {}).get(subject_id)
    zero_neg = bool(data.get("zero_negative_marking", True))
    marks_policy_hi = DEFAULT_MARKS_POLICY_HI if zero_neg else "ऋणात्मक अंकन लागू"

    if not subj:
        return {
            "subject": subject_id,
            "shift_mode": "afternoon",
            "shift_info": {},
            "zero_negative_marking": zero_neg,
            "marks_policy_hi": marks_policy_hi,
            "total_marks": 70,
            "theory_marks": 70,
            "practical_marks": 0,
            "high_yield_units": [],
        }

    shift_mode = str(subj.get("shift") or "afternoon")
    shift_info = dict((data.get("shifts") or {}).get(shift_mode) or {})
    return {
        "subject": subject_id,
        "code": str(subj.get("code") or ""),
        "name": str(subj.get("name") or subject_id),
        "shift_mode": shift_mode,
        "shift_info": shift_info,
        "zero_negative_marking": zero_neg,
        "marks_policy_hi": marks_policy_hi,
        "total_marks": int(subj.get("total_marks") or 100),
        "theory_marks": int(subj.get("theory_marks") or 70),
        "practical_marks": int(subj.get("practical_marks") or 0),
        "high_yield_units": list(subj.get("high_yield_units") or []),
    }


def get_high_yield_weights(subject_id: str, path: Path = BLUEPRINT_YAML) -> List[Dict[str, Any]]:
    """Return unit weights normalized against subject theory_marks (e.g. Optics 13/70)."""
    meta = get_subject_metadata(subject_id, path=path)
    denom = max(1, meta["theory_marks"])
    weights: List[Dict[str, Any]] = []
    for unit in meta["high_yield_units"]:
        marks = int(unit.get("marks") or 0)
        weights.append({
            "unit": str(unit.get("unit") or ""),
            "marks": marks,
            "out_of": denom,
            "weight": round(marks / denom, 4),
            "priority": str(unit.get("priority") or "medium"),
        })
    return weights


def match_unit_weight(subject_id: str, unit_text: str, path: Path = BLUEPRINT_YAML) -> float:
    """Best-effort sampling weight for a question's unit label."""
    if not unit_text:
        return 0.1
    low = unit_text.lower()
    best = 0.0
    for item in get_high_yield_weights(subject_id, path=path):
        u_name = item["unit"].lower()
        tokens = [t for t in u_name.replace("(", " ").replace(")", " ").replace(",", " ").split() if len(t) >= 3]
        if any(tok in low for tok in tokens) or low in u_name:
            best = max(best, item["weight"])
    return best if best > 0.0 else 0.1
