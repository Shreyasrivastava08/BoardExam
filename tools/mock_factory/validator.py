"""Hard-fail validator for mock banks, study packs, Hindi Devanagari, and overlap %."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from tools.mock_factory.config import ALL_SUBJECT_IDS, MOCK_BANKS_DIR, STUDY_PACKS_DIR, load_subject_blueprints

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


def has_devanagari(text: Any) -> bool:
    return bool(DEVANAGARI_RE.search(str(text or "")))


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


def _check_hindi_item(sid: str, label: str, item: Dict[str, Any], errors: List[str]) -> int:
    bad = 0
    is_english = sid == "117-English"
    q_text = item.get("question_text") or item.get("question") or item.get("front") or ""
    if not is_english and not has_devanagari(q_text):
        errors.append(f"{label}: question lacks Devanagari")
        bad += 1
    ans = str(item.get("correct_answer", ""))
    steps = " ".join(str(s) for s in (item.get("solution_steps") or []))
    if not has_devanagari(ans) and not has_devanagari(steps):
        errors.append(f"{label}: answer/solution lacks Devanagari")
        bad += 1
    return bad


def validate_all(
    mock_banks_dir: Path | None = None,
    study_packs_dir: Path | None = None,
    check_hindi: bool = True,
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
        missing_ans = non_hindi = 0
        for m in mocks:
            if m.get("total_marks") != expected_marks:
                errors.append(f"{m['mock_id']}: total_marks {m.get('total_marks')} != {expected_marks}")
            for q in _iter_mock_questions(m):
                if not str(q.get("correct_answer", "")).strip() or not q.get("solution_steps"):
                    missing_ans += 1
                    errors.append(f"{m['mock_id']} {q.get('id')} missing answer/steps")
                if check_hindi:
                    non_hindi += _check_hindi_item(sid, f"{m['mock_id']}:{q.get('id')}", q, errors)
        sp_path = sp_root / f"{sid}.json"
        sp = json.loads(sp_path.read_text(encoding="utf-8")) if sp_path.exists() else {}
        for bucket in ("mcqs", "flashcards", "descriptive"):
            for it in sp.get(bucket, []):
                if not str(it.get("correct_answer", "")).strip() or not it.get("solution_steps"):
                    missing_ans += 1
                    errors.append(f"{sid} {bucket} {it.get('id')} missing answer/steps")
                if check_hindi:
                    non_hindi += _check_hindi_item(sid, f"{sid}:{bucket}:{it.get('id')}", it, errors)
        rows.append({
            "subject": sid, "mocks": len(mocks), "marks": expected_marks,
            "overlap_pct": compute_overlap_pct(mocks),
            "mcqs": len(sp.get("mcqs", [])), "cards": len(sp.get("flashcards", [])),
            "desc": len(sp.get("descriptive", [])), "missing": missing_ans, "non_hindi": non_hindi,
        })
    return len(errors) == 0, rows, errors
