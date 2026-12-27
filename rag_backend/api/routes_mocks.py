"""FastAPI routes for blueprint lookup, mock generation, and solved progress."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from rag_backend.api.storage import load_question_bank
from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage4_mock_engine.csp_solver import InsufficientPoolError, solve_mock_paper
from rag_backend.stage4_mock_engine.schemas import MockPaper, MockRequest

router = APIRouter(prefix="/api/v1", tags=["mocks"])


class MarkSolvedRequest(BaseModel):
    user_id: str = "default"
    question_ids: List[str] = Field(default_factory=list)
    cluster_ids: List[str] = Field(default_factory=list)


@router.get("/blueprints/{subject}")
def get_blueprint(subject: str):
    bps = load_blueprints()
    try:
        bp = bps.get_subject(subject)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    return {"policy": bps.policy.model_dump(), "blueprint": bp.model_dump()}


@router.post("/mocks/generate", response_model=MockPaper)
def generate_mock(payload: MockRequest, request: Request) -> MockPaper:
    bps = load_blueprints()
    store = request.app.state.progress_store
    processed_dir = request.app.state.processed_dir
    pool = load_question_bank(payload.subject, processed_dir=processed_dir)
    solved = set(payload.solved_question_ids)
    if payload.user_id:
        solved.update(store.get_solved(payload.user_id))
    try:
        return solve_mock_paper(
            subject_id=payload.subject,
            pool=pool,
            blueprints=bps,
            solved_question_ids=sorted(solved),
            difficulty_ratios=payload.difficulty_ratios,
            tolerance=payload.tolerance,
            allow_synthetic_fill=payload.allow_synthetic_fill,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except InsufficientPoolError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None


@router.post("/progress/mark-solved")
def mark_solved(payload: MarkSolvedRequest, request: Request):
    store = request.app.state.progress_store
    total = store.mark_solved(payload.user_id, payload.question_ids + payload.cluster_ids)
    return {"user_id": payload.user_id, "total_solved": total}
