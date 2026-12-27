"""Sentence-BERT multilingual embedder (CPU-friendly MiniLM by default)."""

from __future__ import annotations

from typing import List

import numpy as np

DEFAULT_EMBED_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


class MultilingualEmbedder:
    """Encodes Hindi & English questions into L2-normalized embedding vectors."""

    def __init__(self, model_name: str = DEFAULT_EMBED_MODEL) -> None:
        self.model_name = model_name
        self._model = None

    def _ensure_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name, device="cpu")
        return self._model

    def encode(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 1), dtype=np.float32)
        model = self._ensure_model()
        vecs = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        return np.asarray(vecs, dtype=np.float32)
