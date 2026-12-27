"""SQLAlchemy ORM models for papers and extracted questions."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarative class for all ORM models."""


class Paper(Base):
    """Represents a single UP Board question paper PDF."""

    __tablename__ = "papers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    set_code: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    file_path: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    questions: Mapped[list[Question]] = relationship(
        back_populates="paper",
        cascade="all, delete-orphan",
    )


class QuestionCluster(Base):
    """Represents a deduplicated semantic cluster of equivalent questions."""

    __tablename__ = "question_clusters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    chapter: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    representative_en: Mapped[str] = mapped_column(Text, nullable=False, default="")
    representative_hi: Mapped[str] = mapped_column(Text, nullable=False, default="")
    marks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    question_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    bloom_level: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    repeat_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    years_asked: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    set_codes: Mapped[str] = mapped_column(String(256), nullable=False, default="")
    probability_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, index=True)
    probability_tier: Mapped[str] = mapped_column(String(16), nullable=False, default="Low", index=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)

    questions: Mapped[list[Question]] = relationship(back_populates="cluster")


class Question(Base):
    """Represents a bilingual, classified question extracted from a paper."""

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    paper_id: Mapped[int] = mapped_column(
        ForeignKey("papers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    cluster_id: Mapped[int | None] = mapped_column(
        ForeignKey("question_clusters.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    question_no: Mapped[str] = mapped_column(String(32), nullable=False)
    text_en: Mapped[str] = mapped_column(Text, nullable=False, default="")
    text_hi: Mapped[str] = mapped_column(Text, nullable=False, default="")
    marks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    chapter: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    bloom_level: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    question_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    is_in_syllabus: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    paper: Mapped[Paper] = relationship(back_populates="questions")
    cluster: Mapped[QuestionCluster | None] = relationship(back_populates="questions")
