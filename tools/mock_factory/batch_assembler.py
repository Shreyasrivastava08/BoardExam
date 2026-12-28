"""Batch mock assembler with cross-mock anti-repetition and exact UPMSP blueprints."""

from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Any, Dict, List, Set

from rag_backend.config.blueprints import SubjectBlueprint
from tools.mock_factory.config import MOCK_PROFILES
from tools.mock_factory.rag_variant_generator import generate_slot_variant


def assemble_subject_mocks(
    subject_id: str,
    blueprint: SubjectBlueprint,
    corpus: List[Dict[str, Any]],
    mocks_per_subject: int = 5,
    seed: int = 2027,
) -> List[Dict[str, Any]]:
    if not corpus:
        raise ValueError(f"Empty corpus for {subject_id}")
    rng = random.Random(seed)
    used_globally: Set[str] = set()
    mocks: List[Dict[str, Any]] = []
    variant_counter = 0

    for m_idx in range(1, mocks_per_subject + 1):
        profile = MOCK_PROFILES[(m_idx - 1) % len(MOCK_PROFILES)]
        pool = list(corpus)
        rng.shuffle(pool)
        sections_out: List[Dict[str, Any]] = []
        used_in_mock: Set[str] = set()
        pyq_cnt = rag_cnt = verified_cnt = q_total = 0

        def pick_one(q_type: str, marks: int) -> Dict[str, Any]:
            nonlocal variant_counter, pyq_cnt, rag_cnt, verified_cnt, q_total
            # Prefer unused real items matching type, then any unused item, then RAG variant
            fresh = [q for q in pool if q["id"] not in used_globally and q["id"] not in used_in_mock]
            typed = [q for q in fresh if q["question_type"] == q_type]
            if profile != "rag_fresh" and typed:
                chosen = {**typed[0], "marks": marks}
            elif profile != "rag_fresh" and fresh:
                chosen = {**fresh[0], "marks": marks, "question_type": q_type}
            else:
                variant_counter += 1
                base = rng.choice(pool)
                chosen = generate_slot_variant(base, variant_counter, q_type, marks, profile)
            used_globally.add(chosen["id"])
            used_in_mock.add(chosen["id"])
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

        mocks.append({
            "mock_id": f"{subject_id}_mock_{m_idx:02d}",
            "subject": subject_id,
            "title": f"{blueprint.name} Mock {m_idx:02d} ({profile})",
            "profile": profile,
            "total_marks": blueprint.total_marks,
            "duration_min": 195,
            "reading_min": 15,
            "writing_min": 180,
            "negative_marking": 0.0,
            "question_count": q_total,
            "pyq_count": pyq_cnt,
            "rag_count": rag_cnt,
            "verified_count": verified_cnt,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sections": sections_out,
        })
    return mocks
