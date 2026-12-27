"""FastAPI progress sync and deduplication endpoints."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/progress", tags=["progress"])


class MarkSolvedRequest(BaseModel):
    user_id: str = "default"
    question_ids: List[str] = Field(default_factory=list)
    cluster_ids: List[str] = Field(default_factory=list)
    mock_id: Optional[str] = None
    score: Optional[float] = None


@router.post("/mark-solved")
def mark_solved(payload: MarkSolvedRequest, request: Request):
    total = request.app.state.progress_store.mark_solved(
        payload.user_id,
        payload.question_ids + payload.cluster_ids,
        mock_id=payload.mock_id,
        score=payload.score,
    )
    return {"user_id": payload.user_id, "total_solved": total}


@router.get("/{user_id}")
def get_progress(user_id: str, request: Request):
    return request.app.state.progress_store.get_summary(
        user_id, processed_dir=request.app.state.processed_dir
    )
