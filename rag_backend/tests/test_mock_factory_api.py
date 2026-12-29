"""Tests for Render-safe mock catalog, unlimited generation, batch jobs, and solutions."""

from __future__ import annotations

from fastapi.testclient import TestClient

from rag_backend.api.main import create_app


def test_catalog_covers_all_6_subjects() -> None:
    client = TestClient(create_app())
    resp = client.get("/api/v1/mocks/catalog")
    assert resp.status_code == 200
    subjects = resp.json()["subjects"]
    assert len(subjects) == 6
    marks = {s["subject"]: s["blueprint_marks"] for s in subjects}
    assert marks["151-Physics"] == 70
    assert marks["131-Math"] == 100
    assert all(s["corpus_size"] > 0 for s in subjects)


def test_generate_respects_exclude_ids_and_returns_zero_blank_answers() -> None:
    client = TestClient(create_app())
    r1 = client.post("/api/v1/mocks/generate", json={"subject": "physics", "mode": "quick_30m", "seed": 42})
    assert r1.status_code == 200
    m1 = r1.json()
    assert m1["generation_mode"] == "corpus_csp_fallback"
    ids1 = [q["id"] for q in m1["sections"][0]["questions"]]
    assert all(a["correct_answer"] and a["solution_steps"] for a in m1["answer_key"])

    r2 = client.post("/api/v1/mocks/generate", json={"subject": "physics", "mode": "quick_30m", "exclude_question_ids": ids1, "seed": 42})
    assert r2.status_code == 200
    ids2 = [q["id"] for q in r2.json()["sections"][0]["questions"]]
    assert not (set(ids1) & set(ids2))

    sol = client.get(f"/api/v1/mocks/{m1['mock_id']}/solutions")
    assert sol.status_code == 200
    assert len(sol.json()["answer_key"]) == len(ids1)


def test_batch_job_generates_all_6_subjects_exact_marks() -> None:
    client = TestClient(create_app())
    resp = client.post("/api/v1/mocks/generate-batch", json={"subjects": "all", "count_per_subject": 1})
    assert resp.status_code == 200
    job_id = resp.json()["job_id"]
    status = client.get(f"/api/v1/mocks/jobs/{job_id}").json()
    assert status["status"] == "completed"
    assert len(status["completed_subjects"]) == 6
    assert status["results"]["151-Physics"][0]["total_marks"] == 70
    assert status["results"]["101-Hindi"][0]["total_marks"] == 70

    r100 = client.post("/api/v1/mocks/generate", json={"subject": "101-Hindi", "mode": "full", "target_marks": 100})
    assert r100.status_code == 200
    assert r100.json()["total_marks"] == 100
