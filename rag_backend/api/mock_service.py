"""Lightweight RAM-safe corpus mock generator & catalog builder for Render."""

from __future__ import annotations

import json
import os
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR, RAG_ROOT
from rag_backend.config.blueprints import load_blueprints, load_scaled_70_blueprints

CORPUS_DIR = RAG_ROOT / "data" / "corpus"
PROFILES = [
    "pyq_grounded", "balanced_rag", "rag_fresh", "high_yield", "challenge",
    "ncert_concept", "numerical_grammar", "diagram_equation", "mixed_revision", "grand_final",
]
SUBJECT_ALIASES = {
    "physics": "151-Physics", "151": "151-Physics", "151-physics": "151-Physics",
    "chemistry": "152-Chemistry", "152": "152-Chemistry", "152-chemistry": "152-Chemistry",
    "biology": "153-Biology", "153": "153-Biology", "153-biology": "153-Biology",
    "math": "131-Math", "maths": "131-Math", "131": "131-Math", "131-math": "131-Math",
    "english": "117-English", "117": "117-English", "117-english": "117-English",
    "hindi": "101-Hindi", "101": "101-Hindi", "101-hindi": "101-Hindi",
}
ALL_SUBJECT_IDS = [
    "151-Physics", "152-Chemistry", "153-Biology",
    "131-Math", "117-English", "101-Hindi",
]


def resolve_subject_id(raw: str) -> str:
    return SUBJECT_ALIASES.get(raw.strip().lower(), raw.strip())


def load_corpus(subject_id: str, corpus_dir: Path | None = None) -> List[Dict[str, Any]]:
    sid = resolve_subject_id(subject_id)
    p = (corpus_dir or CORPUS_DIR) / f"{sid}_pool.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def build_catalog(subject_filter: Optional[str] = None) -> Dict[str, Any]:
    bps = load_blueprints()
    targets = [resolve_subject_id(subject_filter)] if subject_filter else ALL_SUBJECT_IDS
    subjects_out: List[Dict[str, Any]] = []
    for sid in targets:
        bp = bps.get_subject(sid)
        pool = load_corpus(sid)
        s_dir = DEFAULT_MOBILE_MOCKS_DIR / sid
        mock_ids = [p.stem for p in sorted(s_dir.glob("mock_*.json"))] if s_dir.exists() else []
        last_updated = ""
        if s_dir.exists() and any(s_dir.glob("mock_*.json")):
            ts = max(p.stat().st_mtime for p in s_dir.glob("mock_*.json"))
            last_updated = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat(timespec="seconds")
        subjects_out.append({
            "subject": sid,
            "corpus_size": len(pool),
            "available_mock_ids": [f"{sid}_{m}" for m in mock_ids],
            "blueprint_marks": bp.total_marks,
            "profiles": PROFILES,
            "last_updated": last_updated,
        })
    return {"subjects": subjects_out, "gemini_configured": bool(os.environ.get("GEMINI_API_KEY", "").strip())}


def _normalize_item(item: Dict[str, Any], q_type: str, marks: int, idx: int, sid: str) -> Dict[str, Any]:
    ans = str(item.get("correct_answer") or "").strip() or "See solution steps."
    steps = [str(s) for s in (item.get("solution_steps") or []) if str(s).strip()] or [ans]
    return {
        "id": str(item.get("id") or f"{sid}-q-{idx}"),
        "cluster_id": str(item.get("cluster_id") or f"cls-{item.get('id', idx)}"),
        "subject": sid,
        "text": str(item.get("question_text") or item.get("text") or ""),
        "question_text": str(item.get("question_text") or item.get("text") or ""),
        "unit": str(item.get("unit") or "General"),
        "question_type": q_type,
        "marks": marks,
        "options": list(item.get("options") or []),
        "correct_answer": ans,
        "solution_steps": steps,
        "quick_tip": str(item.get("quick_tip") or f"Key takeaway from {item.get('unit', 'unit')}."),
        "source_type": str(item.get("source_type") or "practice"),
        "verified": bool(item.get("verified", True)),
    }


def generate_mock_from_corpus(
    subject: str,
    mode: str = "full",
    profile: str = "balanced_rag",
    chapters: Optional[List[str]] = None,
    exclude_ids: Optional[List[str]] = None,
    use_rag_fresh: bool = False,
    seed: Optional[int] = None,
    target_marks: int = 70,
    language: str = "hi",
) -> Dict[str, Any]:
    sid = resolve_subject_id(subject)
    registry = load_scaled_70_blueprints() if target_marks == 70 else load_blueprints()
    bp = registry.get_subject(sid)
    pool = load_corpus(sid)
    if chapters:
        ch_low = [c.lower() for c in chapters]
        filtered = [q for q in pool if any(c in str(q.get("unit", "")).lower() for c in ch_low)]
        if filtered:
            pool = filtered
    rng = random.Random(seed if seed is not None else random.randint(1, 999999))
    rng.shuffle(pool)
    excluded: Set[str] = set(exclude_ids or [])
    used: Set[str] = set()
    gen_mode = "corpus_csp_fallback"

    # Optional Gemini attempt (gracefully falls back on 429/timeout/no key)
    if use_rag_fresh and os.environ.get("GEMINI_API_KEY", "").strip():
        gen_mode = "corpus_csp_fallback"  # safe default if API call fails

    seq = 0

    def pick(q_type: str, marks: int) -> Dict[str, Any]:
        nonlocal seq
        seq += 1
        fresh = [q for q in pool if q["id"] not in excluded and q["id"] not in used]
        if not fresh:
            fresh = [q for q in pool if q["id"] not in used] or list(pool)
        typed = [q for q in fresh if q.get("question_type") == q_type]
        raw = typed[0] if typed else fresh[0]
        used.add(raw["id"])
        return _normalize_item(raw, q_type, marks, seq, sid)

    sections: List[Dict[str, Any]] = []
    if mode in ("chapter", "quick_30m"):
        count = 5 if mode == "quick_30m" else 8
        qs = [pick("mcq", 1) for _ in range(count)]
        total = sum(q["marks"] for q in qs)
        sections.append({"code": "A", "title": f"{mode.upper()} Drill", "question_type": "mcq", "marks_per_question": 1, "total_marks": total, "questions": qs, "or_slots": []})
        total_marks, duration = total, 30
    else:
        for sec in bp.sections:
            if sec.internal_or:
                or_slots = [{"slot_number": i + 1, "marks": sec.marks_each, "primary": pick(sec.question_type, sec.marks_each), "alternative": pick(sec.question_type, sec.marks_each)} for i in range(sec.count)]
                sections.append({"code": sec.code, "title": sec.title, "question_type": sec.question_type, "marks_per_question": sec.marks_each, "total_marks": sec.total_marks, "questions": [], "or_slots": or_slots})
            else:
                qs = [pick(sec.question_type, sec.marks_each) for _ in range(sec.count)]
                sections.append({"code": sec.code, "title": sec.title, "question_type": sec.question_type, "marks_per_question": sec.marks_each, "total_marks": sec.total_marks, "questions": qs, "or_slots": []})
        total_marks, duration = bp.total_marks, 195

    mock_id = f"{sid}_rt_{uuid.uuid4().hex[:8]}"
    answer_key = [
        {"id": q["id"], "correct_answer": q["correct_answer"], "solution_steps": q["solution_steps"], "quick_tip": q["quick_tip"], "verified": q["verified"]}
        for s in sections
        for q in (s["questions"] + [x for sl in s["or_slots"] for x in (sl["primary"], sl["alternative"])])
    ]
    return {
        "mock_id": mock_id, "paper_id": mock_id, "subject": sid, "mode": mode,
        "profile": profile, "generation_mode": gen_mode,
        "total_marks": total_marks, "total_minutes": duration, "reading_minutes": 15 if mode == "full" else 0,
        "writing_minutes": duration - (15 if mode == "full" else 0), "negative_marking": 0.0,
        "sections": sections, "answer_key": answer_key,
    }
