"""Hybrid Bloom's Taxonomy classifier: curated verbs + PyTorch BiLSTM model."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

import torch
import torch.nn as nn

BLOOM_LEVELS: List[str] = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]

BLOOM_KEYWORDS: Dict[str, List[str]] = {
    "Remember": ["define", "state", "list", "name", "recall", "write", "परिभाषित", "नाम"],
    "Understand": ["explain", "describe", "discuss", "summarize", "illustrate", "व्याख्या", "वर्णन"],
    "Apply": ["calculate", "solve", "find", "determine", "compute", "use", "गणना", "ज्ञात"],
    "Analyze": ["derive", "compare", "differentiate", "distinguish", "analyze", "सिद्ध", "तुलना"],
    "Evaluate": ["justify", "evaluate", "assess", "prove", "verify", "critique", "समीक्षा"],
    "Create": ["design", "construct", "formulate", "propose", "draw", "sketch", "रचना", "आरेख"],
}


class BiLSTMBloomClassifier(nn.Module):
    """Lightweight bidirectional LSTM classifier over the 6 Bloom's levels."""

    def __init__(self, vocab_size: int = 2000, embed_dim: int = 64, hidden_dim: int = 64) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True, bidirectional=True)
        self.head = nn.Linear(hidden_dim * 2, len(BLOOM_LEVELS))

    def forward(self, token_ids: torch.Tensor) -> torch.Tensor:
        emb = self.embedding(token_ids)
        out, _ = self.lstm(emb)
        pooled = out.mean(dim=1)
        return self.head(pooled)


def _rule_score(text: str) -> Tuple[str | None, float]:
    lower = text.lower()
    words = set(re.findall(r"[\w\u0900-\u097f]+", lower))
    best_lvl, best_hits = None, 0
    for level in reversed(BLOOM_LEVELS):
        hits = sum(1 for kw in BLOOM_KEYWORDS[level] if kw in words or kw in lower)
        if hits > best_hits:
            best_lvl, best_hits = level, hits
    if best_lvl:
        return best_lvl, round(min(0.95, 0.55 + 0.1 * best_hits), 3)
    return None, 0.0


def classify_bloom(
    text: str, model: BiLSTMBloomClassifier | None = None
) -> Tuple[str, float]:
    """Return (bloom_level, confidence) using keyword rules with optional BiLSTM."""
    rule_lvl, rule_conf = _rule_score(text)
    if rule_lvl is not None:
        return rule_lvl, rule_conf
    if model is not None:
        ids = torch.tensor([[abs(hash(w)) % 1999 + 1 for w in text.split()[:32]] or [1]])
        with torch.no_grad():
            probs = torch.softmax(model(ids), dim=-1)[0]
            idx = int(torch.argmax(probs).item())
            return BLOOM_LEVELS[idx], round(float(probs[idx].item()), 3)
    return "Understand", 0.5
