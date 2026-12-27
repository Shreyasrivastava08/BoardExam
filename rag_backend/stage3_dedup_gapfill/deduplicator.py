"""Cosine-similarity semantic deduplicator and 2027 high-probability ranker."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np


def cosine_similarity_matrix(embeddings: np.ndarray) -> np.ndarray:
    if embeddings.size == 0:
        return np.zeros((0, 0), dtype=np.float32)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    safe = np.where(norms == 0, 1.0, norms)
    normed = embeddings / safe
    return np.clip(normed @ normed.T, -1.0, 1.0)


def cluster_duplicates(
    questions: List[Dict[str, Any]],
    embeddings: np.ndarray,
    threshold: float = 0.85,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Cluster questions with cosine similarity >= threshold and track citations."""
    n = len(questions)
    sim = cosine_similarity_matrix(embeddings)
    visited = [False] * n
    clusters: List[Dict[str, Any]] = []
    clustered_questions: List[Dict[str, Any]] = []
    for i in range(n):
        if visited[i]:
            continue
        members: List[int] = [i]
        visited[i] = True
        for j in range(i + 1, n):
            if not visited[j] and float(sim[i, j]) >= threshold:
                visited[j] = True
                members.append(j)
        cluster_id = f"cls-{len(clusters) + 1:04d}"
        canonical = questions[members[0]]
        years = sorted({str(questions[m].get("year", "")) for m in members if questions[m].get("year")})
        sets = sorted({str(questions[m].get("set_code", "")) for m in members if questions[m].get("set_code")})
        refs = [
            {"year": str(questions[m].get("year", "")), "set_code": str(questions[m].get("set_code", ""))}
            for m in members
        ]
        q_ids = [str(questions[m].get("id", f"q-{m}")) for m in members]
        clusters.append({
            "cluster_id": cluster_id,
            "canonical_id": q_ids[0],
            "canonical_text": canonical.get("text", ""),
            "unit": canonical.get("unit", "General"),
            "marks": int(canonical.get("marks", 1)),
            "frequency": len(members),
            "years": years,
            "sets": sets,
            "question_ids": q_ids,
        })
        clustered_questions.append({
            **canonical,
            "id": q_ids[0],
            "cluster_id": cluster_id,
            "frequency": len(members),
            "source_refs": refs,
        })
    clusters.sort(key=lambda c: (-c["frequency"], c["unit"], c["cluster_id"]))
    return clustered_questions, clusters


def write_high_probability_report(
    subject_id: str, clusters: List[Dict[str, Any]], output_path: Path
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "subject": subject_id,
        "total_clusters": len(clusters),
        "rankings": clusters[:100],
    }
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path
