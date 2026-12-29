"""Strict ratio-based Hindi Devanagari, 70-mark & completeness validator (no wrapper cheating)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from tools.mock_factory.bloom_tagger import bloom_distribution
from tools.mock_factory.config import ALL_SUBJECT_IDS, MOCK_BANKS_DIR, STUDY_PACKS_DIR
from tools.mock_factory.similarity_checker import check_mocks_similarity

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
    "[संकल्पना जाँच]",
    "[नया RAG प्रश्न]",
    "(सेट संस्करण #",
    "[Practice Variant]",
    "[Review]",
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
    return 1.0 if dev + lat == 0 else dev / (dev + lat)


def report_true_devanagari_ratio(text: str) -> Dict[str, Any]:
    """Compute true Devanagari / total alphabetic ratio without stripping wrapper phrases."""
    dev = len(DEVANAGARI_RE.findall(text))
    lat = len(LATIN_LETTER_RE.findall(text))
    total_alpha = dev + lat
    true_ratio = 1.0 if total_alpha == 0 else round(dev / total_alpha, 4)
    wrappers_found = [s for s in FORBIDDEN_SNIPPETS if s in text]
    return {
        "devanagari_chars": dev,
        "latin_chars": lat,
        "total_alpha_chars": total_alpha,
        "true_ratio": true_ratio,
        "math_stripped_ratio": round(devanagari_ratio(text), 4),
        "wrapper_phrases_found": wrappers_found,
        "has_wrapper": bool(wrappers_found),
    }


def report_bloom_and_similarity(
    mocks: List[Dict[str, Any]],
    threshold: float = 0.85,
    max_rate_pct: float = 3.0,
) -> Dict[str, Any]:
    """Summarize 6-level Bloom coverage and within/cross-mock near-duplicate rates."""
    all_qs: List[Dict[str, Any]] = []
    for m in mocks:
        all_qs.extend(_iter_mock_questions(m))
    return {
        "bloom": bloom_distribution(all_qs),
        "similarity": check_mocks_similarity(mocks, threshold=threshold, max_rate_pct=max_rate_pct),
    }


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


def _check_item(
    sid: str, label: str, item: Dict[str, Any], errors: List[str]
) -> Tuple[int, int, List[float], List[float], List[float]]:
    bad_hi = bad_tpl = 0
    q_ratios: List[float] = []
    a_ratios: List[float] = []
    s_ratios: List[float] = []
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
        qr, ar, sr = devanagari_ratio(q_text), devanagari_ratio(ans), devanagari_ratio(steps_joined)
        q_ratios.append(qr); a_ratios.append(ar); s_ratios.append(sr)
        if not _is_pure_formula_or_num(q_text) and qr < 0.70:
            errors.append(f"{label}: question Devanagari ratio {qr:.0%} < 70%"); bad_hi += 1
        for opt in item.get("options") or []:
            ostr = str(opt)
            if not _is_pure_formula_or_num(ostr) and devanagari_ratio(ostr) < 0.65:
                errors.append(f"{label}: option '{ostr}' < 65% Devanagari"); bad_hi += 1
        if not _is_pure_formula_or_num(ans) and ar < 0.65:
            errors.append(f"{label}: answer '{ans}' < 65% Devanagari"); bad_hi += 1
        if sr < 0.75:
            errors.append(f"{label}: steps Devanagari ratio {sr:.0%} < 75%"); bad_hi += 1
    else:
        sr, tr = devanagari_ratio(steps_joined), devanagari_ratio(tip)
        s_ratios.append(sr)
        if sr < 0.60:
            errors.append(f"{label}: English steps Devanagari ratio {sr:.0%} < 60%"); bad_hi += 1
        if tip and tr < 0.60:
            errors.append(f"{label}: English quick_tip Devanagari ratio {tr:.0%} < 60%"); bad_hi += 1
    return bad_hi, bad_tpl, q_ratios, a_ratios, s_ratios


def validate_all(
    mock_banks_dir: Path | None = None,
    study_packs_dir: Path | None = None,
    check_hindi: bool = True,
    expected_mocks: int | None = 10,
    expected_marks: int = 70,
) -> Tuple[bool, List[Dict[str, Any]], List[str]]:
    mb_root, sp_root = mock_banks_dir or MOCK_BANKS_DIR, study_packs_dir or STUDY_PACKS_DIR
    errors: List[str] = []
    rows: List[Dict[str, Any]] = []
    for sid in ALL_SUBJECT_IDS:
        s_dir = mb_root / sid
        mock_files = sorted(s_dir.glob("mock_*.json")) if s_dir.exists() else []
        mocks = [json.loads(p.read_text(encoding="utf-8")) for p in mock_files]
        size_mb = round(sum(p.stat().st_size for p in mock_files) / (1024 * 1024), 3)
        if expected_mocks is not None and len(mocks) != expected_mocks:
            errors.append(f"{sid}: mock count {len(mocks)} != {expected_mocks}")
        missing = non_hi = tpl = 0
        q_rs: List[float] = []; a_rs: List[float] = []; s_rs: List[float] = []
        unique_ids = set()
        src_counts: Dict[str, int] = {}
        for m in mocks:
            sec_sum = sum(int(s.get("total_marks", 0)) for s in m.get("sections", []))
            if m.get("total_marks") != expected_marks or sec_sum != expected_marks:
                errors.append(f"{m['mock_id']}: total_marks={m.get('total_marks')}, sec_sum={sec_sum} != {expected_marks}")
            for q in _iter_mock_questions(m):
                unique_ids.add(q.get("id"))
                st = str(q.get("source_type") or "practice")
                src_counts[st] = src_counts.get(st, 0) + 1
                if not str(q.get("correct_answer", "")).strip() or not q.get("solution_steps"):
                    missing += 1; errors.append(f"{m['mock_id']} {q.get('id')} missing answer/steps")
                if check_hindi:
                    nh, tp, qr, ar, sr = _check_item(sid, f"{m['mock_id']}:{q.get('id')}", q, errors)
                    non_hi += nh; tpl += tp; q_rs.extend(qr); a_rs.extend(ar); s_rs.extend(sr)
        sp_path = sp_root / f"{sid}.json"
        sp = json.loads(sp_path.read_text(encoding="utf-8")) if sp_path.exists() else {}
        for bucket in ("mcqs", "flashcards", "descriptive"):
            for it in sp.get(bucket, []):
                if not str(it.get("correct_answer", "")).strip() or not it.get("solution_steps"):
                    missing += 1; errors.append(f"{sid} {bucket} {it.get('id')} missing answer/steps")
                if check_hindi:
                    nh, tp, qr, ar, sr = _check_item(sid, f"{sid}:{bucket}:{it.get('id')}", it, errors)
                    non_hi += nh; tpl += tp; q_rs.extend(qr); a_rs.extend(ar); s_rs.extend(sr)
        avg = lambda xs: round((sum(xs) / len(xs)) * 100.0, 1) if xs else 0.0
        rows.append({
            "subject": sid, "mocks": len(mocks), "marks": expected_marks,
            "pool": len(unique_ids), "overlap_pct": compute_overlap_pct(mocks),
            "hi_q": avg(q_rs), "hi_a": avg(a_rs), "hi_s": avg(s_rs), "tpl": tpl,
            "mcqs": len(sp.get("mcqs", [])), "cards": len(sp.get("flashcards", [])),
            "desc": len(sp.get("descriptive", [])), "missing": missing, "non_hindi": non_hi,
            "size_mb": size_mb, "sources": src_counts,
        })
    return len(errors) == 0, rows, errors
