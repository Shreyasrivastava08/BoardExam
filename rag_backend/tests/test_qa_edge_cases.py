"""QA edge-case tests: Physics 6/6/8/30/20 breakdown, cluster dedup, and PDF route."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from rag_backend.api.main import create_app
from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage4_mock_engine.csp_solver import solve_mock_paper


def test_physics_exact_section_marks_and_cluster_exclusion(physics_pool) -> None:
    bps = load_blueprints()
    # Share cluster_id between two questions to ensure cluster-level blocking
    target_cluster = physics_pool[0].cluster_id
    clone = physics_pool[1].model_copy(update={"id": "phy-clone", "cluster_id": target_cluster})
    pool = physics_pool + [clone]
    paper = solve_mock_paper("151-Physics", pool, bps, solved_question_ids=[physics_pool[0].id], tolerance=0.20)
    assert [s.total_marks for s in paper.sections] == [6, 6, 8, 30, 20]
    used_ids = {q.id for s in paper.sections for q in s.questions}
    used_clusters = {q.cluster_id for s in paper.sections for q in s.questions}
    assert "phy-clone" not in used_ids
    assert target_cluster not in used_clusters


def test_mock_pdf_route_streams_pdf_and_404s_missing(tmp_path: Path) -> None:
    fake_pdf = tmp_path / "mock-123.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4\n%fake\n")
    app = create_app(processed_dir=tmp_path / "proc", db_path=tmp_path / "progress.sqlite")
    client = TestClient(app)

    assert client.get("/api/v1/mocks/does-not-exist/pdf").status_code == 404
    with patch("rag_backend.api.routes_mocks.DEFAULT_MOCK_PDF_DIR", tmp_path):
        resp = client.get("/api/v1/mocks/mock-123/pdf")
        assert resp.status_code == 200
        assert resp.headers["content-type"].startswith("application/pdf")
        assert resp.content.startswith(b"%PDF-")
