"""FastAPI routes for mock catalog, unlimited generation, batch jobs, and solutions."""

from __future__ import annotations

import json
import uuid
from typing import Any, Dict, List, Optional, Union

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request
from pydantic import BaseModel, Field

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR
from rag_backend.api.mock_service import ALL_SUBJECT_IDS, build_catalog, generate_mock_from_corpus
from tools.mock_factory.weightage import get_subject_metadata

router = APIRouter(prefix="/api/v1/mocks", tags=["mock-factory"])


def _attach_realism_metadata(paper: Dict[str, Any]) -> Dict[str, Any]:
    meta = get_subject_metadata(str(paper.get("subject") or ""))
    paper.setdefault("shift_mode", meta["shift_mode"])
    paper.setdefault("zero_negative_marking", meta["zero_negative_marking"])
    paper.setdefault("marks_policy_hi", meta["marks_policy_hi"])
    return paper


class GenerateMockBody(BaseModel):
    subject: str
    mode: str = "full"
    profile: str = "balanced_rag"
    language: str = "hi"
    target_marks: int = Field(default=70, description="70 (unified) or 100 (official non-practical)")
    chapters: Optional[List[str]] = None
    exclude_question_ids: List[str] = Field(default_factory=list)
    use_rag_fresh: bool = False
    seed: Optional[int] = None


class BatchGenerateBody(BaseModel):
    subjects: Union[str, List[str]] = "all"
    count_per_subject: int = Field(default=2, ge=1, le=5)
    profile: str = "balanced_rag"
    language: str = "hi"
    target_marks: int = Field(default=70)
    exclude_question_ids_by_subject: Dict[str, List[str]] = Field(default_factory=dict)
    use_rag_fresh: bool = False


def _ensure_stores(request: Request):
    if not hasattr(request.app.state, "mock_cache"):
        request.app.state.mock_cache = {}
    if not hasattr(request.app.state, "mock_jobs"):
        request.app.state.mock_jobs = {}
    return request.app.state.mock_cache, request.app.state.mock_jobs


def _find_saved_mock(mock_id: str, cache: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if mock_id in cache:
        return cache[mock_id]
    if DEFAULT_MOBILE_MOCKS_DIR.exists():
        for p in DEFAULT_MOBILE_MOCKS_DIR.rglob("*.json"):
            if p.stem == mock_id or f"{p.parent.name}_{p.stem}" == mock_id:
                return json.loads(p.read_text(encoding="utf-8"))
    return None


@router.get("/catalog")
def get_catalog(subject: Optional[str] = Query(default=None)):
    return build_catalog(subject_filter=subject)


@router.post("/generate")
def generate_mock_endpoint(body: GenerateMockBody, request: Request):
    cache, _ = _ensure_stores(request)
    try:
        paper = generate_mock_from_corpus(
            subject=body.subject, mode=body.mode, profile=body.profile,
            chapters=body.chapters, exclude_ids=body.exclude_question_ids,
            use_rag_fresh=body.use_rag_fresh, seed=body.seed,
            target_marks=body.target_marks, language=body.language,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    _attach_realism_metadata(paper)
    cache[paper["mock_id"]] = paper
    return paper


def _run_batch_job(job_id: str, body: BatchGenerateBody, cache: Dict[str, Any], jobs: Dict[str, Any]) -> None:
    targets = ALL_SUBJECT_IDS if body.subjects == "all" else list(body.subjects)
    jobs[job_id]["status"] = "running"
    for sid in targets:
        excl = list(body.exclude_question_ids_by_subject.get(sid, []))
        subj_mocks = []
        for idx in range(body.count_per_subject):
            paper = generate_mock_from_corpus(
                subject=sid, mode="full", profile=body.profile,
                exclude_ids=excl, use_rag_fresh=body.use_rag_fresh, seed=1000 + idx,
                target_marks=body.target_marks, language=body.language,
            )
            _attach_realism_metadata(paper)
            cache[paper["mock_id"]] = paper
            excl.extend(a["id"] for a in paper["answer_key"])
            subj_mocks.append(paper)
        jobs[job_id]["results"][sid] = subj_mocks
        jobs[job_id]["completed_subjects"].append(sid)
    jobs[job_id]["status"] = "completed"


@router.post("/generate-batch")
def generate_batch(body: BatchGenerateBody, background_tasks: BackgroundTasks, request: Request):
    cache, jobs = _ensure_stores(request)
    job_id = f"job-{uuid.uuid4().hex[:8]}"
    jobs[job_id] = {"job_id": job_id, "status": "queued", "completed_subjects": [], "results": {}}
    background_tasks.add_task(_run_batch_job, job_id, body, cache, jobs)
    return {"job_id": job_id, "status": "queued"}


@router.get("/jobs/{job_id}")
def get_job_status(job_id: str, request: Request):
    _, jobs = _ensure_stores(request)
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")
    return jobs[job_id]


@router.get("/{mock_id}")
def get_mock_by_id(mock_id: str, request: Request):
    cache, _ = _ensure_stores(request)
    paper = _find_saved_mock(mock_id, cache)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Mock '{mock_id}' not found.")
    return paper


@router.get("/{mock_id}/solutions")
def get_mock_solutions(mock_id: str, request: Request):
    cache, _ = _ensure_stores(request)
    paper = _find_saved_mock(mock_id, cache)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Mock '{mock_id}' not found.")
    return {"mock_id": mock_id, "subject": paper.get("subject"), "answer_key": paper.get("answer_key", [])}
