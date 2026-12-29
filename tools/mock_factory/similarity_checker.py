"""Offline word/char n-gram TF-IDF cosine similarity near-duplicate checker."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Set, Tuple

_CLEAN_RE = re.compile(r"[^\u0900-\u097FA-Za-z0-9\s]")
_SPACE_RE = re.compile(r"\s+")


def _normalize_text(text: str) -> str:
    return _SPACE_RE.sub(" ", _CLEAN_RE.sub(" ", text.lower())).strip()


def _extract_ngrams(text: str) -> Counter[str]:
    norm = _normalize_text(text)
    if not norm:
        return Counter()
    feats: Counter[str] = Counter()
    words = norm.split()
    for w in words:
        feats[f"w1:{w}"] += 1
    for i in range(len(words) - 1):
        feats[f"w2:{words[i]}_{words[i + 1]}"] += 1
    compact = norm.replace(" ", "_")
    for n in (3, 4, 5):
        if len(compact) >= n:
            for i in range(len(compact) - n + 1):
                feats[f"c{n}:{compact[i:i + n]}"] += 1
    return feats


def _tfidf_vectors(docs: List[str]) -> List[Dict[str, float]]:
    n_docs = len(docs)
    raw_counts = [_extract_ngrams(d) for d in docs]
    df: Counter[str] = Counter()
    for counts in raw_counts:
        for term in counts:
            df[term] += 1
    idf = {term: math.log((n_docs + 1) / (freq + 1)) + 1.0 for term, freq in df.items()}

    vectors: List[Dict[str, float]] = []
    for counts in raw_counts:
        vec = {t: (1.0 + math.log(c)) * idf[t] for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append({t: v / norm for t, v in vec.items()})
    return vectors


def cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    if len(vec_a) > len(vec_b):
        vec_a, vec_b = vec_b, vec_a
    return sum(val * vec_b.get(term, 0.0) for term, val in vec_a.items())


def find_near_duplicates(
    questions: List[Dict[str, Any]],
    threshold: float = 0.85,
    max_rate_pct: float = 3.0,
) -> Dict[str, Any]:
    """Find near-duplicate question pairs within a flat list and flag if > max_rate_pct."""
    total = len(questions)
    if total < 2:
        return {
            "total_questions": total,
            "threshold": threshold,
            "max_rate_pct": max_rate_pct,
            "duplicate_pairs": [],
            "duplicate_count": 0,
            "duplicate_rate_pct": 0.0,
            "flagged": False,
        }

    texts = [str(q.get("question_text") or q.get("text") or "") for q in questions]
    ids = [str(q.get("id") or f"idx_{i}") for i, q in enumerate(questions)]
    vecs = _tfidf_vectors(texts)

    pairs: List[Dict[str, Any]] = []
    dup_indices: Set[int] = set()
    for i in range(total):
        for j in range(i + 1, total):
            sim = cosine_similarity(vecs[i], vecs[j])
            if sim >= threshold:
                dup_indices.add(j)
                pairs.append({
                    "id_a": ids[i],
                    "id_b": ids[j],
                    "similarity": round(sim, 4),
                })

    rate_pct = round((len(dup_indices) / total) * 100.0, 2)
    return {
        "total_questions": total,
        "threshold": threshold,
        "max_rate_pct": max_rate_pct,
        "duplicate_pairs": pairs,
        "duplicate_count": len(dup_indices),
        "duplicate_rate_pct": rate_pct,
        "flagged": rate_pct > max_rate_pct,
    }


def iter_questions_from_mocks(mocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    qs: List[Dict[str, Any]] = []
    for mock in mocks:
        for sec in mock.get("sections", []):
            qs.extend(sec.get("questions", []))
            for slot in sec.get("or_slots", []):
                qs.extend([slot["primary"], slot["alternative"]])
    return qs


def check_mocks_similarity(
    mocks: List[Dict[str, Any]],
    threshold: float = 0.85,
    max_rate_pct: float = 3.0,
) -> Dict[str, Any]:
    """Check near-duplicates both within individual mocks and across all mocks."""
    all_qs = iter_questions_from_mocks(mocks)
    overall = find_near_duplicates(all_qs, threshold=threshold, max_rate_pct=max_rate_pct)
    within: Dict[str, Dict[str, Any]] = {}
    for m in mocks:
        mid = str(m.get("mock_id") or "mock")
        mqs = iter_questions_from_mocks([m])
        res = find_near_duplicates(mqs, threshold=threshold, max_rate_pct=max_rate_pct)
        if res["duplicate_pairs"]:
            within[mid] = res
    return {"overall": overall, "within_flagged_mocks": within}
