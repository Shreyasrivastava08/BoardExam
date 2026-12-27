"""Tests for Stage 3 cosine deduplication and Stage 4 CSP backtracking solver."""

from __future__ import annotations

import numpy as np

from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage3_dedup_gapfill.deduplicator import cluster_duplicates
from rag_backend.stage4_mock_engine.csp_solver import solve_mock_paper


def test_cosine_dedup_merges_rephrased_duplicates() -> None:
    questions = [
        {"id": "q1", "text": "State Gauss law", "year": "2023", "set_code": "GA", "unit": "Electrostatics", "marks": 3},
        {"id": "q2", "text": "Write Gauss law in electrostatics", "year": "2025", "set_code": "GB", "unit": "Electrostatics", "marks": 3},
        {"id": "q3", "text": "Explain Snell law", "year": "2024", "set_code": "GC", "unit": "Optics", "marks": 2},
    ]
    # First two vectors nearly identical (cosine > 0.99); third orthogonal
    embeddings = np.array([
        [1.0, 0.0, 0.0],
        [0.99, 0.14, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=np.float32)
    clustered, clusters = cluster_duplicates(questions, embeddings, threshold=0.85)
    assert len(clustered) == 2
    assert clusters[0]["frequency"] == 2
    assert clusters[0]["years"] == ["2023", "2025"]
    assert clusters[0]["sets"] == ["GA", "GB"]


def test_csp_solver_physics_70_marks_with_or_pairs(physics_pool) -> None:
    bps = load_blueprints()
    paper = solve_mock_paper("151-Physics", physics_pool, bps, tolerance=0.20)
    assert paper.total_marks == 70
    assert len(paper.sections) == 5
    sec_e = paper.sections[4]
    assert sec_e.code == "E"
    assert len(sec_e.or_slots) == 4
    or_ids = {s.primary.id for s in sec_e.or_slots} | {s.alternative.id for s in sec_e.or_slots}
    assert len(or_ids) == 8
    # Verify difficulty distribution stays near 30/50/20
    total_q = sum(paper.difficulty_summary.values())
    assert paper.difficulty_summary["Easy"] / total_q >= 0.10
    assert paper.difficulty_summary["Medium"] / total_q >= 0.30
    assert paper.difficulty_summary["Hard"] / total_q >= 0.05


def test_csp_solver_math_100_marks_and_zero_solved_overlap(math_pool) -> None:
    bps = load_blueprints()
    solved = [math_pool[0].id, math_pool[1].id]
    paper = solve_mock_paper("131-Math", math_pool, bps, solved_question_ids=solved, tolerance=0.20)
    assert paper.total_marks == 100
    used_ids = set()
    used_clusters = set()
    for sec in paper.sections:
        for q in sec.questions:
            used_ids.add(q.id)
            used_clusters.add(q.cluster_id)
        for slot in sec.or_slots:
            used_ids.update([slot.primary.id, slot.alternative.id])
            used_clusters.update([slot.primary.cluster_id, slot.alternative.cluster_id])
    assert not (used_ids & set(solved))
    assert len(used_ids) == len(used_clusters)
