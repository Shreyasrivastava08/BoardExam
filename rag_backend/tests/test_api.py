"""FastAPI endpoint tests via TestClient with temporary JSON/SQLite storage."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from rag_backend.api.main import create_app


def test_api_endpoints_health_topics_mocks_and_progress(tmp_path: Path, physics_pool) -> None:
    proc = tmp_path / "processed"
    subj_dir = proc / "151-Physics"
    subj_dir.mkdir(parents=True)
    (subj_dir / "question_bank.json").write_text(
        json.dumps([q.model_dump() for q in physics_pool]), encoding="utf-8"
    )
    (subj_dir / "high_probability_2027.json").write_text(
        json.dumps({"subject": "151-Physics", "rankings": [{"cluster_id": "cls-1", "frequency": 4}]}),
        encoding="utf-8",
    )
    app = create_app(processed_dir=proc, db_path=tmp_path / "progress.sqlite")
    client = TestClient(app)

    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/api/v1/blueprints/151-Physics").json()["blueprint"]["total_marks"] == 70

    topics = client.get("/api/v1/topics/high-probability/151-Physics")
    assert topics.status_code == 200
    assert topics.json()["rankings"][0]["frequency"] == 4

    mock_resp = client.post("/api/v1/mocks/generate", json={"subject": "151-Physics", "user_id": "u1", "tolerance": 0.2})
    assert mock_resp.status_code == 200
    assert mock_resp.json()["total_marks"] == 70

    mark = client.post("/api/v1/progress/mark-solved", json={"user_id": "u1", "question_ids": ["phy-A-00"]})
    assert mark.status_code == 200
    assert mark.json()["total_solved"] == 1
