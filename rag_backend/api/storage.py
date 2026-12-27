"""Lightweight JSON/SQLite storage for question banks, rankings, and solved IDs."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from rag_backend import DEFAULT_PROCESSED_DIR
from rag_backend.stage4_mock_engine.schemas import Question


class ProgressStore:
    """SQLite-backed store tracking solved question/cluster IDs per user."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or (DEFAULT_PROCESSED_DIR.parent / "progress.sqlite")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS solved ("
                "user_id TEXT NOT NULL, item_id TEXT NOT NULL, PRIMARY KEY (user_id, item_id))"
            )

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def mark_solved(self, user_id: str, item_ids: List[str]) -> int:
        with self._conn() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO solved (user_id, item_id) VALUES (?, ?)",
                [(user_id, i) for i in item_ids if i],
            )
            conn.commit()
        return len(self.get_solved(user_id))

    def get_solved(self, user_id: str) -> List[str]:
        with self._conn() as conn:
            rows = conn.execute("SELECT item_id FROM solved WHERE user_id = ?", (user_id,)).fetchall()
        return [r[0] for r in rows]


def load_question_bank(subject_id: str, processed_dir: Path | None = None) -> List[Question]:
    path = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id / "question_bank.json"
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Question.model_validate(item) for item in raw]


def load_high_probability(subject_id: str, processed_dir: Path | None = None) -> Dict[str, Any]:
    path = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id / "high_probability_2027.json"
    if not path.exists():
        return {"subject": subject_id, "rankings": []}
    return json.loads(path.read_text(encoding="utf-8"))
