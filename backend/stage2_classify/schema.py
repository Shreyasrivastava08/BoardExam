"""Pydantic schemas and subject-aware prompt builder for Stage 2 classification."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from backend.config.subjects import SubjectConfig, get_subject

BloomLevel = Literal["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
DifficultyLevel = Literal["Easy", "Medium", "Hard"]
QuestionType = Literal["MCQ", "Very Short", "Short", "Long"]

PHYSICS_CHAPTERS: tuple[str, ...] = get_subject("physics").unit_names

_LANGUAGE_RULES: dict[str, str] = {
    "bilingual": "Preserve BOTH English (text_en) and Hindi (text_hi) verbatim, including MCQ options and formulas.",
    "en": "Preserve the English text verbatim in text_en and leave text_hi as an empty string.",
    "hi": "Preserve the Hindi (Devanagari) text verbatim in text_hi and leave text_en as an empty string.",
}


class ExtractedQuestion(BaseModel):
    """Single extracted and classified question parsed from a paper page."""

    question_no: str = Field(description="Question number as printed, e.g. '1(a)' or '3'")
    text_en: str = Field(default="", description="Full English text with options if applicable")
    text_hi: str = Field(default="", description="Full Hindi text with options if applicable")
    marks: int | None = Field(default=None, description="Marks allotted to this question")
    chapter: str = Field(description="Closest UP Board syllabus unit/chapter name")
    bloom_level: BloomLevel = Field(description="Bloom's Taxonomy cognitive level")
    difficulty: DifficultyLevel = Field(description="Estimated difficulty level")
    question_type: QuestionType = Field(description="MCQ, Very Short, Short, or Long")


class PageExtraction(BaseModel):
    """All questions extracted from a single scanned paper page."""

    questions: list[ExtractedQuestion] = Field(default_factory=list)


def build_extraction_prompt(subject: str | SubjectConfig = "physics") -> str:
    """Build a subject- and language-aware OCR and classification prompt."""
    cfg = get_subject(subject) if isinstance(subject, str) else subject
    chapters = "\n".join(f"- {name}" for name in cfg.unit_names)
    lang_rule = _LANGUAGE_RULES.get(cfg.language_mode, _LANGUAGE_RULES["bilingual"])
    return (
        f"You are an expert UP Board (UPMSP) {cfg.display_name} examiner and OCR parser.\n"
        "Extract EVERY question printed on this page into the JSON schema.\n"
        "Rules:\n"
        f"1. {lang_rule}\n"
        "2. Strip page headers, footers, roll-number boxes, instructions, and page numbers.\n"
        "3. If a page contains no questions (cover/instructions/solutions only), return an empty list.\n"
        "4. Assign marks, question_type (MCQ/Very Short/Short/Long), difficulty (Easy/Medium/Hard), "
        "and bloom_level (Remember/Understand/Apply/Analyze/Evaluate/Create).\n"
        f"5. Map chapter to the closest {cfg.display_name} unit below (or exact out-of-syllabus topic):\n"
        f"{chapters}"
    )
