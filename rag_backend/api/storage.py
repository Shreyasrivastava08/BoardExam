"""SQLite-backed progress store and JSON question bank/ranking loaders."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from rag_backend import DEFAULT_PROCESSED_DIR
from rag_backend.stage4_mock_engine.schemas import Question


class ProgressStore:
    """Tracks solved question/cluster IDs and mock attempt history per user."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or (DEFAULT_PROCESSED_DIR.parent / "progress.sqlite")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS solved ("
                "user_id TEXT NOT NULL, item_id TEXT NOT NULL, PRIMARY KEY (user_id, item_id))"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS attempts ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, "
                "mock_id TEXT, score REAL, completed_at TEXT NOT NULL)"
            )

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def mark_solved(
        self, user_id: str, item_ids: List[str], mock_id: str | None = None, score: float | None = None
    ) -> int:
        with self._conn() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO solved (user_id, item_id) VALUES (?, ?)",
                [(user_id, i) for i in item_ids if i],
            )
            if mock_id or score is not None:
                now = datetime.now(timezone.utc).isoformat(timespec="seconds")
                conn.execute(
                    "INSERT INTO attempts (user_id, mock_id, score, completed_at) VALUES (?, ?, ?, ?)",
                    (user_id, mock_id, score, now),
                )
            conn.commit()
        return len(self.get_solved(user_id))

    def get_solved(self, user_id: str) -> List[str]:
        with self._conn() as conn:
            rows = conn.execute("SELECT item_id FROM solved WHERE user_id = ?", (user_id,)).fetchall()
        return [r[0] for r in rows]

    def get_summary(self, user_id: str, processed_dir: Path | None = None) -> Dict[str, Any]:
        solved_set = set(self.get_solved(user_id))
        with self._conn() as conn:
            attempts = conn.execute(
                "SELECT completed_at FROM attempts WHERE user_id = ? ORDER BY completed_at DESC",
                (user_id,),
            ).fetchall()
        dates = sorted({r[0][:10] for r in attempts}, reverse=True)
        root = processed_dir or DEFAULT_PROCESSED_DIR
        by_subject: Dict[str, int] = {}
        unit_totals: Dict[str, int] = {}
        unit_solved: Dict[str, int] = {}
        if root.exists():
            for bank_file in root.rglob("question_bank.json"):
                subj = bank_file.parent.name
                items = load_question_bank(subj, processed_dir=root)
                hit = 0
                for q in items:
                    unit_totals[q.unit] = unit_totals.get(q.unit, 0) + 1
                    if q.id in solved_set or q.cluster_id in solved_set:
                        hit += 1
                        unit_solved[q.unit] = unit_solved.get(q.unit, 0) + 1
                by_subject[subj] = hit
        weak_units = [
            u for u, total in sorted(unit_totals.items())
            if total > 0 and (unit_solved.get(u, 0) / total) < 0.5
        ]
        return {
            "user_id": user_id,
            "total_solved": len(solved_set),
            "solved_by_subject": by_subject,
            "streak_days": len(dates),
            "weak_units": weak_units,
        }


def load_question_bank(subject_id: str, processed_dir: Path | None = None) -> List[Question]:
    path = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id / "question_bank.json"
    if not path.exists():
        return []
    return [Question.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))]


def load_high_probability(subject_id: str, processed_dir: Path | None = None) -> Dict[str, Any]:
    path = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id / "high_probability_2027.json"
    if not path.exists():
        return {"subject": subject_id, "rankings": []}
    return json.loads(path.read_text(encoding="utf-8"))
