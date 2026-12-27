"""Generate UPMSP step-by-step answer keys via Gemini and verify with SymPy."""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict

from rag_backend.stage4_mock_engine.numerical_verifier import verify_answer_key
from rag_backend.stage4_mock_engine.schemas import AnswerKey, Question, VerificationResult

logger = logging.getLogger(__name__)


def _parse_key(raw_text: str) -> AnswerKey:
    cleaned = raw_text.strip().removeprefix("```json").removesuffix("```").strip()
    data: Dict[str, Any] = json.loads(cleaned)
    return AnswerKey.model_validate(data)


def _call_gemini(prompt: str, api_key: str, model_name: str = "gemini-2.5-flash") -> str:
    from google import genai

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(model=model_name, contents=prompt)
    return resp.text or ""


def generate_and_verify_answer_key(
    question: Question,
    api_key_env: str = "GEMINI_API_KEY",
    model_name: str = "gemini-2.5-flash",
) -> AnswerKey:
    """Generate a step-by-step UPMSP solution and deterministically verify numericals."""
    api_key = os.environ.get(api_key_env, "").strip()
    if not api_key:
        return AnswerKey(
            final_answer="",
            is_numerical=False,
            verification=VerificationResult(status="not_applicable", verifier_method="none", notes="GEMINI_API_KEY not set."),
        )
    prompt = (
        f"Provide a UPMSP Class 12 marking-scheme answer key for this {question.marks}-mark "
        f"{question.subject} question:\n{question.text}\n"
        "Return ONLY JSON matching: "
        '{"steps":[{"step_number":1,"explanation":"...","formula_or_equation":"...","step_marks":1.0}],'
        '"final_answer":"...","is_numerical":true/false,'
        '"verification_spec":{"variables":{},"expression":"...","claimed_numeric_value":null,"claimed_symbolic_expr":null,"unit":""}}'
    )
    try:
        key = _parse_key(_call_gemini(prompt, api_key, model_name))
    except Exception as exc:
        logger.warning("Solution generation failed for %s: %s", question.id, exc)
        return AnswerKey(
            is_numerical=False,
            verification=VerificationResult(status="needs_review", verifier_method="none", notes=str(exc)),
        )

    def _repair(bad_key: AnswerKey, mismatch: VerificationResult) -> AnswerKey:
        fix_prompt = (
            f"Your previous answer key for '{question.text}' failed SymPy verification.\n"
            f"Mismatch notes: {mismatch.notes}\n"
            f"Previous JSON: {bad_key.model_dump_json()}\n"
            "Fix the arithmetic/expression and return ONLY valid corrected JSON."
        )
        try:
            return _parse_key(_call_gemini(fix_prompt, api_key, model_name))
        except Exception:
            return bad_key

    return verify_answer_key(key, repair_fn=_repair)
