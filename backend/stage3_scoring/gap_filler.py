"""Gemini-powered synthetic gap-filler for underrepresented syllabus units."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field

from backend.config.subjects import get_subject
from backend.stage1_ingest.gemini_ocr import BACKEND_ENV_PATH, DEFAULT_MODEL
from backend.stage2_classify.schema import BloomLevel, DifficultyLevel, QuestionType
from backend.stage3_scoring.scorer import score_cluster

MIN_CLUSTERS_PER_UNIT = 3


class SyntheticQuestion(BaseModel):
    text_en: str = Field(default="", description="Question in clear English (empty if Hindi-only)")
    text_hi: str = Field(default="", description="Question in clear Hindi (empty if English-only)")
    marks: int = Field(description="Marks allotted (1, 2, 3, 5, or 8)")
    question_type: QuestionType
    bloom_level: BloomLevel
    difficulty: DifficultyLevel


class GapQuestions(BaseModel):
    questions: list[SyntheticQuestion] = Field(default_factory=list)


def find_underrepresented_units(
    counts: dict[str, int],
    subject: str = "physics",
    min_count: int = MIN_CLUSTERS_PER_UNIT,
) -> list[tuple[str, int]]:
    cfg = get_subject(subject)
    return [
        (chapter, min_count - counts.get(chapter, 0))
        for chapter in cfg.unit_names
        if min_count - counts.get(chapter, 0) > 0
    ]


def generate_gap_questions(chapter: str, count: int, subject: str = "physics") -> list[dict]:
    load_dotenv(dotenv_path=BACKEND_ENV_PATH)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(f"GEMINI_API_KEY is not set in {BACKEND_ENV_PATH}.")

    cfg = get_subject(subject)
    lang_hint = {
        "bilingual": "Provide both English (text_en) and Hindi (text_hi).",
        "en": "Provide English text in text_en and leave text_hi empty.",
        "hi": "Provide Hindi text in text_hi and leave text_en empty.",
    }.get(cfg.language_mode, "Provide both English (text_en) and Hindi (text_hi).")

    client = genai.Client(api_key=api_key)
    prompt = (
        f"Generate {count} original, high-probability UP Board (UPMSP) {cfg.display_name} "
        f"practice questions for the 2027 exam from unit '{chapter}'. {lang_hint} "
        "Include marks, question_type, bloom_level, and difficulty."
    )
    interaction = client.interactions.create(
        model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL),
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": GapQuestions.model_json_schema(),
        },
    )
    if not interaction.output_text:
        return []
    parsed = GapQuestions.model_validate_json(interaction.output_text)
    results: list[dict] = []
    for q in parsed.questions[:count]:
        score, tier = score_cluster(
            repeat_count=1, years=[], marks=q.marks, chapter=chapter,
            is_in_syllabus=True, unit_weightage=cfg.units,
        )
        results.append({
            "chapter": chapter, "representative_en": q.text_en, "representative_hi": q.text_hi,
            "marks": q.marks, "question_type": q.question_type, "bloom_level": q.bloom_level,
            "difficulty": q.difficulty, "probability_score": score, "probability_tier": tier,
        })
    return results
