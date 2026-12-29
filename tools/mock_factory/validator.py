"""Strict ratio-based Hindi Devanagari & completeness validator (no prefix cheating)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from tools.mock_factory.config import ALL_SUBJECT_IDS, MOCK_BANKS_DIR, STUDY_PACKS_DIR, load_subject_blueprints

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
FIVE_LATIN_WORDS_RE = re.compile(r"\b(?:[A-Za-z]{2,}\s+){4,}[A-Za-z]{2,}\b")
FORBIDDEN_SNIPPETS = (
    "Identify the concept in unit",
    "Therefore, the correct answer is",
    "— सही उत्तर लिखिए।",
    "चरण 1 (",
    "चरण 2 (",
    "चरण 3 (",
)


MATH_UNIT_RE = re.compile(
    r"\b(?:sin|cos|tan|cot|sec|cosec|log|ln|exp|adj|mol|atm|max|min|dx|dy|dt|dl|dA|dB|qvB|kQ|"
    r"NaCl|HCl|HCHO|NaOH|KOH|COCl|Fe|Sc|Zr|Hf|CN|NH|CH|SO|NO|Cu|Ag|DNA|RNA|PCR|BOD|CFC|GMO|"
    r"UV|AC|DC|SI|LCR|SHE|BM|MeV|Ohm|Hz|Wb|Pa|eV|cm|mm|kg|mA|kJ)\b"
)


def _strip_math_and_units(text: str) -> str:
    cleaned = re.sub(r"विकल्प\s+[A-D]:?", " ", text)
    cleaned = MATH_UNIT_RE.sub(" ", cleaned)
    return re.sub(r"[0-9.,+\-*/=^()\[\]{}%°×÷·∫∮∑√∞πλερμντφθΔΦΛΣΩαβγ₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻≡→⇒≤≥≠±_'`\"|;:?।∩∪]", " ", cleaned)


def devanagari_ratio(text: str) -> float:
    cleaned = _strip_math_and_units(text)
    dev = len(DEVANAGARI_RE.findall(cleaned))
    lat = len(LATIN_LETTER_RE.findall(cleaned))
    if dev + lat == 0:
        return 1.0
    return dev / (dev + lat)


def _is_pure_formula_or_num(text: str) -> bool:
    stripped = _strip_math_and_units(text)
    no_vars = re.sub(r"[A-Z][a-z]?[0-9₀-₉]*", "", stripped)
    no_vars = re.sub(r"(?<![a-z])[a-z]{1,2}(?![a-z])", "", no_vars)
    return len(re.findall(r"[a-z]{4,}", no_vars)) == 0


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
    total_pairs, sum_ratio = 0, 0.0
    for i in range(len(id_sets)):
        for j in range(i + 1, len(id_sets)):
            sum_ratio += len(id_sets[i] & id_sets[j]) / max(1, min(len(id_sets[i]), len(id_sets[j])))
            total_pairs += 1
    return round((sum_ratio / max(1, total_pairs)) * 100.0, 1)


def _check_item(sid: str, label: str, item: Dict[str, Any], errors: List[str]) -> Tuple[int, int, List[float]]:
    bad_hi = bad_tpl = 0
    ratios: List[float] = []
    is_eng = sid == "117-English"
    q_text = str(item.get("question_text") or item.get("question") or item.get("front") or "")
    ans = str(item.get("correct_answer") or "")
    steps = [str(s) for s in (item.get("solution_steps") or [])]
    steps_joined = " ".join(steps)
    tip = str(item.get("quick_tip") or "")
    blob = " | ".join([q_text, ans, steps_joined, tip, " ".join(str(o) for o in (item.get("options") or []))])

    for snip in FORBIDDEN_SNIPPETS:
        if snip in blob:
            errors.append(f"{label}: forbidden snippet '{snip}'")
            bad_tpl += 1
    if not is_eng and FIVE_LATIN_WORDS_RE.search(steps_joined):
        errors.append(f"{label}: 5+ consecutive Latin words in solution_steps")
        bad_tpl += 1

    if not is_eng:
        qr = devanagari_ratio(q_text)
        ratios.append(qr)
        if not _is_pure_formula_or_num(q_text) and qr < 0.70:
            errors.append(f"{label}: question Devanagari ratio {qr:.0%} < 70%")
            bad_hi += 1
        for opt in item.get("options") or []:
            ostr = str(opt)
            if not _is_pure_formula_or_num(ostr) and devanagari_ratio(ostr) < 0.65:
                errors.append(f"{label}: option '{ostr}' < 65% Devanagari")
                bad_hi += 1
        if not _is_pure_formula_or_num(ans) and devanagari_ratio(ans) < 0.65:
            errors.append(f"{label}: answer '{ans}' < 65% Devanagari")
            bad_hi += 1
        sr = devanagari_ratio(steps_joined)
        ratios.append(sr)
        if sr < 0.75:
            errors.append(f"{label}: steps Devanagari ratio {sr:.0%} < 75%")
            bad_hi += 1
    else:
        sr = devanagari_ratio(steps_joined)
        tr = devanagari_ratio(tip)
        ratios.extend([sr, tr])
        if sr < 0.60:
            errors.append(f"{label}: English steps Devanagari ratio {sr:.0%} < 60%")
            bad_hi += 1
        if tip and tr < 0.60:
            errors.append(f"{label}: English quick_tip Devanagari ratio {tr:.0%} < 60%")
            bad_hi += 1
    return bad_hi, bad_tpl, ratios


def validate_all(
    mock_banks_dir: Path | None = None,
    study_packs_dir: Path | None = None,
    check_hindi: bool = True,
) -> Tuple[bool, List[Dict[str, Any]], List[str]]:
    mb_root, sp_root = mock_banks_dir or MOCK_BANKS_DIR, study_packs_dir or STUDY_PACKS_DIR
    bps = load_subject_blueprints()
    errors: List[str] = []
    rows: List[Dict[str, Any]] = []
    for sid in ALL_SUBJECT_IDS:
        expected = bps[sid].total_marks
        s_dir = mb_root / sid
        mocks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(s_dir.glob("mock_*.json"))] if s_dir.exists() else []
        missing = non_hi = tpl = 0
        ratios: List[float] = []
        for m in mocks:
            if m.get("total_marks") != expected:
                errors.append(f"{m['mock_id']}: total_marks {m.get('total_marks')} != {expected}")
            for q in _iter_mock_questions(m):
                if not str(q.get("correct_answer", "")).strip() or not q.get("solution_steps"):
                    missing += 1
                    errors.append(f"{m['mock_id']} {q.get('id')} missing answer/steps")
                if check_hindi:
                    nh, tp, rs = _check_item(sid, f"{m['mock_id']}:{q.get('id')}", q, errors)
                    non_hi += nh; tpl += tp; ratios.extend(rs)
        sp_path = sp_root / f"{sid}.json"
        sp = json.loads(sp_path.read_text(encoding="utf-8")) if sp_path.exists() else {}
        for bucket in ("mcqs", "flashcards", "descriptive"):
            for it in sp.get(bucket, []):
                if not str(it.get("correct_answer", "")).strip() or not it.get("solution_steps"):
                    missing += 1
                    errors.append(f"{sid} {bucket} {it.get('id')} missing answer/steps")
                if check_hindi:
                    nh, tp, rs = _check_item(sid, f"{sid}:{bucket}:{it.get('id')}", it, errors)
                    non_hi += nh; tpl += tp; ratios.extend(rs)
        hi_pct = round((sum(ratios) / len(ratios)) * 100.0, 1) if ratios else 0.0
        rows.append({
            "subject": sid, "mocks": len(mocks), "marks": expected,
            "overlap_pct": compute_overlap_pct(mocks), "hi_pct": hi_pct, "tpl": tpl,
            "mcqs": len(sp.get("mcqs", [])), "cards": len(sp.get("flashcards", [])),
            "desc": len(sp.get("descriptive", [])), "missing": missing, "non_hindi": non_hi,
        })
    return len(errors) == 0, rows, errors
