"""FastAPI routes for 2027 high-probability repeated topic rankings."""

from __future__ import annotations

from fastapi import APIRouter, Request

from rag_backend.api.storage import load_high_probability

router = APIRouter(prefix="/api/v1/topics", tags=["topics"])


@router.get("/high-probability/{subject}")
def get_high_probability_topics(subject: str, request: Request):
    return load_high_probability(subject, processed_dir=request.app.state.processed_dir)
