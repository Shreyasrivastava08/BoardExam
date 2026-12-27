"""Optional Gemini few-shot gap-filler for under-represented syllabus units."""

from __future__ import annotations

import json
import logging
import os
from collections import Counter
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def find_unit_gaps(
    questions: List[Dict[str, Any]], unit_titles: List[str], min_per_unit: int = 3
) -> Dict[str, int]:
    counts = Counter(q.get("unit", "General") for q in questions)
    return {unit: min_per_unit - counts[unit] for unit in unit_titles if counts[unit] < min_per_unit}


def generate_synthetic_questions(
    subject_id: str,
    unit: str,
    needed: int,
    marks: int = 3,
    api_key_env: str = "GEMINI_API_KEY",
    model_name: str = "gemini-2.5-flash",
) -> List[Dict[str, Any]]:
    """Generate JSON-validated practice questions via Gemini; skip cleanly if no key."""
    api_key = os.environ.get(api_key_env, "").strip()
    if not api_key or needed <= 0:
        logger.info("Skipping synthetic gap-fill for %s / %s (missing key or count=0)", subject_id, unit)
        return []
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Generate {needed} original UPMSP Class 12 {subject_id} exam questions for unit '{unit}' "
            f"worth {marks} marks each. Return ONLY a JSON array of objects with keys: "
            "text, marks, question_type, bloom_level, difficulty."
        )
        resp = client.models.generate_content(model=model_name, contents=prompt)
        raw = json.loads(resp.text.strip().removeprefix("```json").removesuffix("```").strip())
        items: List[Dict[str, Any]] = []
        for idx, row in enumerate(raw[:needed], start=1):
            items.append({
                "id": f"syn-{subject_id}-{abs(hash(unit)) % 9999}-{idx}",
                "cluster_id": f"syn-cls-{abs(hash(unit)) % 9999}-{idx}",
                "subject": subject_id,
                "text": str(row.get("text", "")),
                "marks": int(row.get("marks", marks)),
                "unit": unit,
                "question_type": str(row.get("question_type", "short_2")),
                "bloom_level": str(row.get("bloom_level", "Understand")),
                "difficulty": str(row.get("difficulty", "Medium")),
                "source_refs": [],
                "is_synthetic": True,
                "confidence": 0.7,
            })
        return [q for q in items if q["text"]]
    except Exception as exc:
        logger.warning("Gemini gap-fill skipped for %s / %s: %s", subject_id, unit, exc)
        return []
