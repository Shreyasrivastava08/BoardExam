"""UP Board Class 12 blueprints keyed by subject slug (70m Science, 100m others)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SectionSpec:
    code: str
    title: str
    count: int
    marks_each: int
    question_type: str
    has_internal_or: bool = False

    @property
    def total_marks(self) -> int:
        return self.count * self.marks_each


_SCIENCE_70: tuple[SectionSpec, ...] = (
    SectionSpec("A", "Multiple Choice Questions (MCQ)", 6, 1, "MCQ"),
    SectionSpec("B", "Very Short Answer Questions", 6, 1, "Very Short"),
    SectionSpec("C", "Short Answer Questions (Type I)", 4, 2, "Short"),
    SectionSpec("D", "Short Answer / Numerical Questions (Type II)", 10, 3, "Short"),
    SectionSpec("E", "Long Answer Questions (with internal OR)", 4, 5, "Long", has_internal_or=True),
)

_MATHS_100: tuple[SectionSpec, ...] = (
    SectionSpec("A", "Multiple Choice Questions (MCQ)", 5, 1, "MCQ"),
    SectionSpec("B", "Very Short Answer Questions", 5, 1, "Very Short"),
    SectionSpec("C", "Short Answer Questions (Type I)", 8, 2, "Short"),
    SectionSpec("D", "Short Answer Questions (Type II)", 10, 5, "Short"),
    SectionSpec("E", "Long Answer Questions (with internal OR)", 3, 8, "Long", has_internal_or=True),
)

_ENGLISH_100: tuple[SectionSpec, ...] = (
    SectionSpec("A", "Reading Comprehension", 5, 3, "Short"),
    SectionSpec("B", "Writing (Article & Letter)", 2, 10, "Long", has_internal_or=True),
    SectionSpec("C", "Grammar & Translation", 10, 2, "Short"),
    SectionSpec("D", "Literature Short Answer", 5, 4, "Short"),
    SectionSpec("E", "Literature Long Answer / Central Idea", 3, 8, "Long", has_internal_or=True),
)

_HINDI_100: tuple[SectionSpec, ...] = (
    SectionSpec("A", "Gadya evam Padya Sahitya (MCQ)", 10, 1, "MCQ"),
    SectionSpec("B", "Gadyansh / Padyansh Aadharit Prashn", 4, 5, "Short"),
    SectionSpec("C", "Sahityik Parichay evam Khandkavya", 4, 5, "Short", has_internal_or=True),
    SectionSpec("D", "Sanskrit Digdarshika evam Vyakaran", 10, 4, "Short"),
    SectionSpec("E", "Nibandh evam Patra Lekhan", 2, 5, "Long", has_internal_or=True),
)

SUBJECT_BLUEPRINTS: dict[str, tuple[SectionSpec, ...]] = {
    "physics": _SCIENCE_70,
    "chemistry": _SCIENCE_70,
    "biology": _SCIENCE_70,
    "maths": _MATHS_100,
    "english": _ENGLISH_100,
    "hindi": _HINDI_100,
}

PHYSICS_EXAM_META = {
    "subject": "Physics",
    "target_year": 2027,
    "duration": "3 hours 15 minutes",
    "total_marks": 70,
    "negative_marking": 0,
}

PHYSICS_SECTIONS: tuple[SectionSpec, ...] = SUBJECT_BLUEPRINTS["physics"]


def get_blueprint(subject: str) -> tuple[SectionSpec, ...]:
    return SUBJECT_BLUEPRINTS.get(subject.strip().lower(), _SCIENCE_70)
