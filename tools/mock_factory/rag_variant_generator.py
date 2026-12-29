"""Generate unique RAG variant questions grounded in corpus concepts."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List

from tools.mock_factory.config import get_gemini_api_key


def _make_deterministic_variant(
    base: Dict[str, Any], variant_idx: int, target_type: str, marks: int, profile: str
) -> Dict[str, Any]:
    unit = base.get("unit", "Core Unit")
    q_text = str(base.get("question_text", "")).strip()
    ans = str(base.get("correct_answer", "")).strip() or "See solution steps."
    steps = list(base.get("solution_steps") or [f"Apply the standard {unit} concept."])
    tip = str(base.get("quick_tip") or f"Key formula/idea from {unit}.")
    prefix = {
        "balanced_rag": "[संकल्पना जाँच]",
        "rag_fresh": "[नया RAG प्रश्न]",
        "high_yield": "[महत्वपूर्ण अध्याय]",
        "challenge": "[अनुप्रयोग प्रश्न]",
    }.get(profile, "[अभ्यास]")
    return {
        "id": f"rag-{base['subject'][:3].lower()}-{profile[:3]}-v{variant_idx:03d}",
        "subject": base["subject"],
        "unit": unit,
        "question_type": target_type,
        "marks": marks,
        "difficulty": "Hard" if profile == "challenge" else ("Medium" if marks >= 2 else "Easy"),
        "question_text": f"{prefix} {q_text} (सेट संस्करण #{variant_idx})",
        "options": list(base.get("options") or []),
        "correct_answer": ans,
        "solution_steps": steps,
        "quick_tip": tip,
        "source_type": "rag_generated",
        "verified": bool(base.get("verified", True)),
        "answer_discrepancy": False,
    }


def generate_slot_variant(
    base: Dict[str, Any],
    variant_idx: int,
    target_type: str,
    marks: int,
    profile: str,
    caller: Callable[[str, str], str] | None = None,
) -> Dict[str, Any]:
    """Generate a unique RAG variant via Gemini when API key is set, else grounded fallback."""
    api_key = get_gemini_api_key()
    if caller or api_key:
        prompt = (
            f"Create ONE original UPMSP Class 12 {base['subject']} question ({marks} marks, {target_type}) "
            f"for unit '{base['unit']}' inspired by: {base['question_text']}. "
            "Return JSON with keys: question_text, options (array or []), correct_answer, solution_steps (array), quick_tip."
        )
        try:
            if caller:
                raw = caller(prompt, api_key)
            else:
                from google import genai

                resp = genai.Client(api_key=api_key).models.generate_content(model="gemini-2.5-flash", contents=prompt)
                raw = resp.text or ""
            cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            data = json.loads(cleaned)
            if data.get("question_text") and data.get("correct_answer") and data.get("solution_steps"):
                return {
                    "id": f"rag-{base['subject'][:3].lower()}-{profile[:3]}-v{variant_idx:03d}",
                    "subject": base["subject"],
                    "unit": base["unit"],
                    "question_type": target_type,
                    "marks": marks,
                    "difficulty": "Hard" if profile == "challenge" else "Medium",
                    "question_text": str(data["question_text"]),
                    "options": list(data.get("options") or []),
                    "correct_answer": str(data["correct_answer"]),
                    "solution_steps": list(data["solution_steps"]),
                    "quick_tip": str(data.get("quick_tip") or ""),
                    "source_type": "rag_generated",
                    "verified": False,
                    "answer_discrepancy": False,
                }
        except Exception:
            pass
    return _make_deterministic_variant(base, variant_idx, target_type, marks, profile)
