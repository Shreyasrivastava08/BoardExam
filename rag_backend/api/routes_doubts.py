"""Grounded PYQ doubt-solver endpoint with cosine retrieval and Gemini fallback."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import numpy as np
from fastapi import APIRouter, Request
from pydantic import BaseModel

from content_pipeline.normalize.bilingual_normalizer import normalize_bilingual_query
from rag_backend.api.storage import load_question_bank
from rag_backend.stage3_dedup_gapfill.embedder import MultilingualEmbedder
from rag_backend.validators.sympy_validator import validate_answer_math

router = APIRouter(prefix="/api/v1/doubts", tags=["doubts"])


class DoubtRequest(BaseModel):
    subject: str
    query: str
    unit: Optional[str] = None
    language: str = "hi"
    top_k: int = 3


def _retrieve_top_k(query: str, items: List[Any], top_k: int, embedder: Any) -> List[Dict[str, Any]]:
    if not items:
        return []
    vecs = embedder.encode([query] + [q.text for q in items])
    q_vec = vecs[0]
    doc_vecs = vecs[1:]
    norms_q = np.linalg.norm(q_vec) or 1.0
    norms_d = np.where(np.linalg.norm(doc_vecs, axis=1) == 0, 1.0, np.linalg.norm(doc_vecs, axis=1))
    scores = (doc_vecs @ q_vec) / (norms_d * norms_q)
    ranked = sorted(zip(items, scores.tolist()), key=lambda p: p[1], reverse=True)[:top_k]
    citations: List[Dict[str, Any]] = []
    for item, score in ranked:
        ref = item.source_refs[0] if item.source_refs else None
        citations.append({
            "question_id": item.id,
            "year": ref.year if ref else "",
            "set_code": ref.set_code if ref else "",
            "unit": item.unit,
            "text": item.text,
            "answer": item.answer_key.final_answer if item.answer_key else "",
            "similarity_score": round(max(0.0, float(score)), 3),
        })
    return citations


@router.post("/ask")
def ask_doubt(payload: DoubtRequest, request: Request):
    items = load_question_bank(payload.subject, processed_dir=request.app.state.processed_dir)
    if payload.unit:
        u = payload.unit.lower()
        items = [q for q in items if u in q.unit.lower()]
    embedder = getattr(request.app.state, "embedder", None) or MultilingualEmbedder()
    normalized_query = normalize_bilingual_query(payload.query)
    citations = _retrieve_top_k(normalized_query, items, max(1, payload.top_k), embedder)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and citations:
        try:
            from google import genai

            ctx = "\n".join(f"- [{c['question_id']}] {c['text']} (Ans: {c['answer']})" for c in citations)
            prompt = (
                f"UPMSP कक्षा 12 {payload.subject} के इस प्रश्न का चरणबद्ध उत्तर केवल नीचे दिए गए PYQ बैंक के आधार पर "
                f"{'सरल हिन्दी (देवनागरी)' if payload.language == 'hi' else payload.language} में दें।\n"
                f"प्रश्न: {payload.query}\nबैंक:\n{ctx}"
            )
            resp = genai.Client(api_key=api_key).models.generate_content(model="gemini-2.5-flash", contents=prompt)
            answer = resp.text or ""
            return {"answer": answer, "citations": citations, "grounded": True, "mode": "llm_grounded", **validate_answer_math(answer)}
        except Exception:
            pass
    if citations:
        fallback = "\n".join(
            f"{i}. [{c['year']} {c['set_code']}] {c['text']} → {c['answer'] or 'See PYQ solution.'}"
            for i, c in enumerate(citations, start=1)
        )
        return {"answer": fallback, "citations": citations, "grounded": True, "mode": "retrieval_only", **validate_answer_math(fallback)}
    empty_msg = "No matching PYQ found yet for this subject."
    return {"answer": empty_msg, "citations": [], "grounded": False, "mode": "empty", **validate_answer_math(empty_msg)}
