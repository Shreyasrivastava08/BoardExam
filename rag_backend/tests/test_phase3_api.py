"""Tests for Phase 3 chapter/full mocks, progress dedup, and grounded doubt solver."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from rag_backend.api.main import create_app


class FakeEmbedder:
    """Deterministic unit-vector embedder for fast offline doubt retrieval tests."""

    def encode(self, texts: list[str]) -> np.ndarray:
        vecs = []
        for t in texts:
            tl = t.lower()
            v = [
                1.0 if "gauss" in tl or "flux" in tl else 0.0,
                1.0 if "snell" in tl or "optic" in tl else 0.0,
                0.1,
            ]
            vecs.append(v)
        return np.asarray(vecs, dtype=np.float32)


def _setup_app(tmp_path: Path, physics_pool) -> TestClient:
    proc = tmp_path / "processed"
    subj_dir = proc / "151-Physics"
    subj_dir.mkdir(parents=True)
    # Tag one item clearly for Gauss law retrieval
    items = [q.model_dump() for q in physics_pool]
    items[0]["text"] = "State Gauss law for electric flux."
    items[0]["unit"] = "Electrostatics"
    items[0]["source_refs"] = [{"year": "2025", "set_code": "GA"}]
    items[0]["answer_key"] = {
        "steps": [{"step_number": 1, "explanation": "State flux formula", "formula_or_equation": "Phi=q/e0", "step_marks": 1.0}],
        "final_answer": "Phi = q / epsilon_0",
        "is_numerical": False,
        "verification": {"status": "not_applicable", "verifier_method": "none", "notes": ""},
    }
    (subj_dir / "question_bank.json").write_text(json.dumps(items), encoding="utf-8")
    app = create_app(processed_dir=proc, db_path=tmp_path / "progress.sqlite", embedder=FakeEmbedder())
    return TestClient(app)


def test_chapter_and_full_mocks_exclude_solved_ids(tmp_path: Path, physics_pool) -> None:
    client = _setup_app(tmp_path, physics_pool)

    # Full mode respects 70-mark Physics blueprint
    full = client.post("/api/v1/mocks/generate", json={"subject": "151-Physics", "mode": "full", "user_id": "s1", "tolerance": 0.2})
    assert full.status_code == 200
    assert full.json()["total_marks"] == 70

    # Mark first two questions solved
    q0 = physics_pool[0].id
    q1 = physics_pool[1].id
    mark = client.post("/api/v1/progress/mark-solved", json={"user_id": "s1", "question_ids": [q0, q1], "mock_id": "m1", "score": 62})
    assert mark.status_code == 200
    assert mark.json()["total_solved"] == 2

    # Progress summary returns counts and streak
    summary = client.get("/api/v1/progress/s1")
    assert summary.status_code == 200
    assert summary.json()["total_solved"] == 2
    assert summary.json()["streak_days"] >= 1

    # Chapter mock must exclude solved q0/q1
    ch = client.post("/api/v1/mocks/generate", json={"subject": "151-Physics", "mode": "chapter", "unit": "Electrostatics", "question_count": 3, "user_id": "s1"})
    assert ch.status_code == 200
    ch_ids = [q["id"] for q in ch.json()["sections"][0]["questions"]]
    assert q0 not in ch_ids and q1 not in ch_ids


def test_grounded_doubt_solver_fallback_without_gemini_key(tmp_path: Path, physics_pool, monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = _setup_app(tmp_path, physics_pool)
    resp = client.post("/api/v1/doubts/ask", json={"subject": "151-Physics", "query": "Explain Gauss law electric flux"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["grounded"] is True
    assert data["mode"] == "retrieval_only"
    assert len(data["citations"]) >= 1
    assert data["citations"][0]["year"] == "2025"
    assert data["citations"][0]["set_code"] == "GA"
