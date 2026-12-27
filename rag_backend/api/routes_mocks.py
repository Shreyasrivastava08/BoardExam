"""FastAPI routes for full/chapter mock generation and JSON/PDF retrieval."""

from __future__ import annotations

import json
import uuid
from collections import Counter
from pathlib import Path
from typing import List

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR
from rag_backend.api.storage import load_question_bank
from rag_backend.config.blueprints import load_blueprints
from rag_backend.stage4_mock_engine.csp_solver import InsufficientPoolError, solve_mock_paper
from rag_backend.stage4_mock_engine.pdf_exporter import DEFAULT_MOCK_PDF_DIR, export_mock_pdf
from rag_backend.stage4_mock_engine.schemas import MockPaper, MockRequest, MockSection, Question

router = APIRouter(prefix="/api/v1", tags=["mocks"])


def _find_mock_json(mock_id: str, root: Path = DEFAULT_MOBILE_MOCKS_DIR) -> Path | None:
    if not root.exists():
        return None
    matches = list(root.rglob(f"mock_{mock_id}.json"))
    return matches[0] if matches else None


def _build_chapter_mock(payload: MockRequest, pool: List[Question], solved: set[str]) -> MockPaper:
    blocked = {q.cluster_id for q in pool if q.id in solved}
    unit_key = (payload.unit or "").strip().lower()
    candidates = [
        q for q in pool
        if q.id not in solved
        and q.cluster_id not in blocked
        and (not unit_key or unit_key in q.unit.lower())
        and (payload.allow_synthetic_fill or not q.is_synthetic)
    ]
    picked = candidates[: max(1, payload.question_count)]
    if not picked:
        raise InsufficientPoolError(f"No unsolved questions found for unit '{payload.unit or 'all'}'.")
    total_marks = sum(q.marks for q in picked)
    return MockPaper(
        paper_id=f"ch-{payload.subject}-{uuid.uuid4().hex[:8]}",
        subject=payload.subject,
        total_marks=total_marks,
        total_minutes=max(15, len(picked) * 5),
        reading_minutes=5,
        writing_minutes=max(10, len(picked) * 5 - 5),
        negative_marking=0.0,
        sections=[MockSection(
            code="A", title=f"Chapter Drill: {payload.unit or 'Mixed'}",
            question_type="mixed", marks_per_question=picked[0].marks,
            total_marks=total_marks, questions=picked,
        )],
        difficulty_summary=dict(Counter(q.difficulty for q in picked)),
        unit_coverage=dict(Counter(q.unit for q in picked)),
    )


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
    pool = load_question_bank(payload.subject, processed_dir=request.app.state.processed_dir)
    solved = set(payload.solved_question_ids)
    if payload.user_id:
        solved.update(request.app.state.progress_store.get_solved(payload.user_id))
    try:
        if payload.mode == "chapter":
            return _build_chapter_mock(payload, pool, solved)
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
        pdf_path = export_mock_pdf(MockPaper.model_validate(json.loads(json_path.read_text(encoding="utf-8"))))
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=f"{mock_id}.pdf")
