"""SQLite database engine, initialization, and session helpers."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from backend.db.models import Base

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "board_exam.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    future=True,
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def _ensure_question_cluster_column() -> None:
    """Safely migrate existing SQLite questions table by adding cluster_id."""
    with engine.begin() as conn:
        cols = {row[1] for row in conn.execute(text("PRAGMA table_info(questions)"))}
        if "cluster_id" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE questions ADD COLUMN cluster_id INTEGER "
                    "REFERENCES question_clusters(id) ON DELETE SET NULL"
                )
            )


def init_db() -> None:
    """Create the data directory, all tables, and apply lightweight migrations."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _ensure_question_cluster_column()


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Provide a transactional SQLAlchemy session."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """Yield a session for FastAPI dependency injection."""
    with get_session() as session:
        yield session
