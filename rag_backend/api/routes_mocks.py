"""FastAPI routes for blueprint lookup, mock JSON/PDF delivery, and progress."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR
from rag_backend.api.storage import load_question_bank
from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage4_mock_engine.csp_solver import InsufficientPoolError, solve_mock_paper
from rag_backend.stage4_mock_engine.pdf_exporter import DEFAULT_MOCK_PDF_DIR, export_mock_pdf
from rag_backend.stage4_mock_engine.schemas import MockPaper, MockRequest

router = APIRouter(prefix="/api/v1", tags=["mocks"])


class MarkSolvedRequest(BaseModel):
    user_id: str = "default"
    question_ids: List[str] = Field(default_factory=list)
    cluster_ids: List[str] = Field(default_factory=list)


def _find_mock_json(mock_id: str, root: Path = DEFAULT_MOBILE_MOCKS_DIR) -> Path | None:
    if not root.exists():
        return None
    matches = list(root.rglob(f"mock_{mock_id}.json"))
    return matches[0] if matches else None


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
    pool = load_question_bank(payload.subject, processed_dir=request.app.state.processed_dir)
    solved = set(payload.solved_question_ids)
    if payload.user_id:
        solved.update(store.get_solved(payload.user_id))
    try:
        return solve_mock_paper(
            subject_id=payload.subject, pool=pool, blueprints=bps,
            solved_question_ids=sorted(solved), difficulty_ratios=payload.difficulty_ratios,
            tolerance=payload.tolerance, allow_synthetic_fill=payload.allow_synthetic_fill,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except InsufficientPoolError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None


@router.get("/mocks/{mock_id}/json", response_model=MockPaper)
def get_mock_json(mock_id: str) -> MockPaper:
    path = _find_mock_json(mock_id)
    if not path:
        raise HTTPException(status_code=404, detail=f"Mock '{mock_id}' not found.")
    return MockPaper.model_validate(json.loads(path.read_text(encoding="utf-8")))


@router.get("/mocks/{mock_id}/pdf")
def get_mock_pdf(mock_id: str):
    pdf_path = DEFAULT_MOCK_PDF_DIR / f"{mock_id}.pdf"
    if not pdf_path.exists():
        json_path = _find_mock_json(mock_id)
        if not json_path:
            raise HTTPException(status_code=404, detail=f"Mock '{mock_id}' not found.")
        paper = MockPaper.model_validate(json.loads(json_path.read_text(encoding="utf-8")))
        pdf_path = export_mock_pdf(paper)
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=f"{mock_id}.pdf")


@router.post("/progress/mark-solved")
def mark_solved(payload: MarkSolvedRequest, request: Request):
    total = request.app.state.progress_store.mark_solved(
        payload.user_id, payload.question_ids + payload.cluster_ids
    )
    return {"user_id": payload.user_id, "total_solved": total}
