"""Sentence-BERT embedding and cosine-similarity clustering for deduplication."""

from __future__ import annotations

from collections import defaultdict
from typing import Sequence

from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_THRESHOLD = 0.85


class _UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def build_embeddings(texts: Sequence[str], model_name: str = MODEL_NAME):
    """Encode question texts into normalized vectors using Sentence-BERT."""
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    return model.encode(list(texts), normalize_embeddings=True, show_progress_bar=False)


def cluster_indices(embeddings, threshold: float = DEFAULT_THRESHOLD) -> list[list[int]]:
    """Group item indices whose pairwise cosine similarity is >= threshold."""
    n = len(embeddings)
    if n == 0:
        return []
    if n == 1:
        return [[0]]

    sim = cosine_similarity(embeddings)
    uf = _UnionFind(n)
    for i in range(n):
        for j in range(i + 1, n):
            if sim[i, j] >= threshold:
                uf.union(i, j)

    groups: dict[int, list[int]] = defaultdict(list)
    for idx in range(n):
        groups[uf.find(idx)].append(idx)
    return list(groups.values())


def cluster_question_texts(
    texts: Sequence[str],
    threshold: float = DEFAULT_THRESHOLD,
    model_name: str = MODEL_NAME,
) -> list[list[int]]:
    """Encode texts and return semantic clusters of indices."""
    if not texts:
        return []
    embeddings = build_embeddings(texts, model_name=model_name)
    return cluster_indices(embeddings, threshold=threshold)
