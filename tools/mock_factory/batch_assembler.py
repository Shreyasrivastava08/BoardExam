"""Batch mock assembler: 10 unique 70-mark mocks per subject with cross-mock cooldown."""

from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict, List, Set

from rag_backend.config.blueprints import SubjectBlueprint
from tools.mock_factory.bloom_tagger import tag_question
from tools.mock_factory.config import MOCK_PROFILES, PROFILE_LABELS_HI
from tools.mock_factory.rubric_builder import build_step_marking
from tools.mock_factory.weightage import get_subject_metadata, match_unit_weight


def assemble_subject_mocks(
    subject_id: str,
    blueprint: SubjectBlueprint,
    corpus: List[Dict[str, Any]],
    mocks_per_subject: int = 10,
    seed: int = 2027,
) -> List[Dict[str, Any]]:
    if not corpus:
        raise ValueError(f"Empty corpus for {subject_id}")
    rng = random.Random(seed)
    used_globally: Set[str] = set()
    usage_count: Dict[str, int] = {q["id"]: 0 for q in corpus}
    subj_meta = get_subject_metadata(subject_id)
    mocks: List[Dict[str, Any]] = []

    for m_idx in range(1, mocks_per_subject + 1):
        profile = MOCK_PROFILES[(m_idx - 1) % len(MOCK_PROFILES)]
        pool = list(corpus)
        rng.shuffle(pool)
        sections_out: List[Dict[str, Any]] = []
        used_in_mock: Set[str] = set()
        pyq_cnt = rag_cnt = verified_cnt = q_total = 0

        def pick_one(q_type: str, marks: int) -> Dict[str, Any]:
            nonlocal pyq_cnt, rag_cnt, verified_cnt, q_total
            # Strict cross-mock cooldown: prefer unused globally, then least-used not in this mock
            not_in_mock = [q for q in pool if q["id"] not in used_in_mock]
            if not not_in_mock:
                not_in_mock = list(pool)
            min_used = min(usage_count.get(q["id"], 0) for q in not_in_mock)
            candidates = [q for q in not_in_mock if usage_count.get(q["id"], 0) == min_used]
            typed = [q for q in candidates if q["question_type"] == q_type]
            if not typed:
                typed = [q for q in not_in_mock if q["id"] not in used_globally and q["question_type"] == q_type]
            if profile == "high_yield" and typed:
                typed.sort(key=lambda q: match_unit_weight(subject_id, str(q.get("unit") or "")), reverse=True)
            chosen_base = typed[0] if typed else candidates[0]
            chosen = {**chosen_base, "marks": marks, "question_type": q_type}
            chosen["bloom_level"] = tag_question(chosen)
            rubric = build_step_marking(chosen)
            if rubric:
                chosen["step_marking"] = rubric
            used_globally.add(chosen["id"])
            used_in_mock.add(chosen["id"])
            usage_count[chosen["id"]] = usage_count.get(chosen["id"], 0) + 1
            q_total += 1
            if chosen.get("source_type") == "rag_generated":
                rag_cnt += 1
            else:
                pyq_cnt += 1
            if chosen.get("verified"):
                verified_cnt += 1
            return chosen

        for sec in blueprint.sections:
            questions: List[Dict[str, Any]] = []
            or_slots: List[Dict[str, Any]] = []
            if sec.internal_or:
                for s_no in range(1, sec.count + 1):
                    or_slots.append({
                        "slot_number": s_no,
                        "marks": sec.marks_each,
                        "primary": pick_one(sec.question_type, sec.marks_each),
                        "alternative": pick_one(sec.question_type, sec.marks_each),
                    })
            else:
                for _ in range(sec.count):
                    questions.append(pick_one(sec.question_type, sec.marks_each))
            sections_out.append({
                "code": sec.code,
                "title": sec.title,
                "question_type": sec.question_type,
                "marks_per_question": sec.marks_each,
                "total_marks": sec.total_marks,
                "questions": questions,
                "or_slots": or_slots,
            })

        total_sec_marks = sum(s["total_marks"] for s in sections_out)
        mocks.append({
            "mock_id": f"{subject_id}_mock_{m_idx:02d}",
            "subject": subject_id,
            "title": f"{blueprint.name} मॉक {m_idx:02d} — {PROFILE_LABELS_HI.get(profile, profile)}",
            "profile": profile,
            "profile_label_hi": PROFILE_LABELS_HI.get(profile, profile),
            "blueprint_mode": blueprint.blueprint_mode,
            "total_marks": total_sec_marks,
            "duration_min": 195,
            "reading_min": 15,
            "writing_min": 180,
            "negative_marking": 0.0,
            "shift_mode": subj_meta["shift_mode"],
            "zero_negative_marking": subj_meta["zero_negative_marking"],
            "marks_policy_hi": subj_meta["marks_policy_hi"],
            "question_count": q_total,
            "pyq_count": pyq_cnt,
            "rag_count": rag_cnt,
            "verified_count": verified_cnt,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sections": sections_out,
        })
    return mocks
