"""Hard-fail validator for generated mock banks, study packs, and overlap %."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from tools.mock_factory.config import ALL_SUBJECT_IDS, MOCK_BANKS_DIR, STUDY_PACKS_DIR, load_subject_blueprints


def _iter_mock_questions(mock: Dict[str, Any]) -> List[Dict[str, Any]]:
    qs: List[Dict[str, Any]] = []
    for sec in mock.get("sections", []):
        qs.extend(sec.get("questions", []))
        for slot in sec.get("or_slots", []):
            qs.extend([slot["primary"], slot["alternative"]])
    return qs


def compute_overlap_pct(mocks: List[Dict[str, Any]]) -> float:
    if len(mocks) < 2:
        return 0.0
    id_sets = [{q["id"] for q in _iter_mock_questions(m)} for m in mocks]
    total_pairs = 0
    sum_ratio = 0.0
    for i in range(len(id_sets)):
        for j in range(i + 1, len(id_sets)):
            denom = max(1, min(len(id_sets[i]), len(id_sets[j])))
            sum_ratio += len(id_sets[i] & id_sets[j]) / denom
            total_pairs += 1
    return round((sum_ratio / max(1, total_pairs)) * 100.0, 1)


def validate_all(
    mock_banks_dir: Path | None = None,
    study_packs_dir: Path | None = None,
) -> Tuple[bool, List[Dict[str, Any]], List[str]]:
    mb_root = mock_banks_dir or MOCK_BANKS_DIR
    sp_root = study_packs_dir or STUDY_PACKS_DIR
    bps = load_subject_blueprints()
    errors: List[str] = []
    rows: List[Dict[str, Any]] = []

    for sid in ALL_SUBJECT_IDS:
        expected_marks = bps[sid].total_marks
        s_dir = mb_root / sid
        mocks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(s_dir.glob("mock_*.json"))] if s_dir.exists() else []
        missing_ans = 0
        for m in mocks:
            if m.get("total_marks") != expected_marks:
                errors.append(f"{m['mock_id']}: total_marks {m.get('total_marks')} != {expected_marks}")
            for q in _iter_mock_questions(m):
                if not str(q.get("correct_answer", "")).strip() or not q.get("solution_steps"):
                    missing_ans += 1
                    errors.append(f"{m['mock_id']} {q.get('id')} missing answer/steps")
        sp_path = sp_root / f"{sid}.json"
        sp = json.loads(sp_path.read_text(encoding="utf-8")) if sp_path.exists() else {}
        for bucket in ("mcqs", "flashcards", "descriptive"):
            for it in sp.get(bucket, []):
                if not str(it.get("correct_answer", "")).strip() or not it.get("solution_steps"):
                    missing_ans += 1
                    errors.append(f"{sid} {bucket} {it.get('id')} missing answer/steps")
        rows.append({
            "subject": sid,
            "mocks": len(mocks),
            "marks": expected_marks,
            "overlap_pct": compute_overlap_pct(mocks),
            "mcqs": len(sp.get("mcqs", [])),
            "cards": len(sp.get("flashcards", [])),
            "desc": len(sp.get("descriptive", [])),
            "missing": missing_ans,
        })
    return len(errors) == 0, rows, errors
