"""Strict Pydantic v2 schemas for mock papers, answer keys, and verification."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class SourceRef(BaseModel):
    year: str = ""
    set_code: str = ""


class SolutionStep(BaseModel):
    step_number: int
    explanation: str
    formula_or_equation: str = ""
    step_marks: float = 0.0


class VerificationSpec(BaseModel):
    variables: Dict[str, str] = Field(default_factory=dict)
    expression: str = ""
    claimed_numeric_value: Optional[float] = None
    claimed_symbolic_expr: Optional[str] = None
    unit: str = ""
    expected_unit: str = ""


class VerificationResult(BaseModel):
    status: Literal["verified", "needs_review", "not_applicable"] = "not_applicable"
    verifier_method: Literal["sympy", "none"] = "none"
    expected_value: Optional[str] = None
    computed_value: Optional[str] = None
    notes: str = ""


class AnswerKey(BaseModel):
    steps: List[SolutionStep] = Field(default_factory=list)
    final_answer: str = ""
    is_numerical: bool = False
    verification: VerificationResult = Field(default_factory=VerificationResult)
    verification_spec: Optional[VerificationSpec] = None


class Question(BaseModel):
    id: str
    cluster_id: str
    subject: str
    text: str
    marks: int
    unit: str
    question_type: str
    bloom_level: str = "Understand"
    difficulty: str = "Medium"
    source_refs: List[SourceRef] = Field(default_factory=list)
    is_synthetic: bool = False
    confidence: float = 0.75
    options: List[str] = Field(default_factory=list)
    answer_index: Optional[int] = None
    answer_key: Optional[AnswerKey] = None


class QuestionCluster(BaseModel):
    cluster_id: str
    canonical_id: str
    canonical_text: str
    unit: str
    marks: int
    frequency: int
    years: List[str] = Field(default_factory=list)
    sets: List[str] = Field(default_factory=list)
    question_ids: List[str] = Field(default_factory=list)


class OrSlot(BaseModel):
    slot_number: int
    marks: int
    primary: Question
    alternative: Question


class MockSection(BaseModel):
    code: str
    title: str
    question_type: str
    marks_per_question: int
    total_marks: int
    questions: List[Question] = Field(default_factory=list)
    or_slots: List[OrSlot] = Field(default_factory=list)


class MockPaper(BaseModel):
    paper_id: str
    subject: str
    total_marks: int
    total_minutes: int = 195
    reading_minutes: int = 15
    writing_minutes: int = 180
    negative_marking: float = 0.0
    sections: List[MockSection]
    difficulty_summary: Dict[str, int]
    unit_coverage: Dict[str, int]


class MockRequest(BaseModel):
    subject: str
    mode: Literal["full", "chapter"] = "full"
    unit: Optional[str] = None
    question_count: int = 5
    user_id: Optional[str] = None
    solved_question_ids: List[str] = Field(default_factory=list)
    difficulty_ratios: Dict[str, float] = Field(
        default_factory=lambda: {"Easy": 0.30, "Medium": 0.50, "Hard": 0.20}
    )
    tolerance: float = 0.15
    allow_synthetic_fill: bool = True
