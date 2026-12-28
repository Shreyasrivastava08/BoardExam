"""FastAPI application entrypoint for Render / Docker cloud deployment."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from rag_backend import DEFAULT_PROCESSED_DIR
from rag_backend.api.routes_doubts import router as doubts_router
from rag_backend.api.routes_mock_factory import router as mock_factory_router
from rag_backend.api.routes_mocks import router as mocks_router
from rag_backend.api.routes_progress import router as progress_router
from rag_backend.api.routes_topics import router as topics_router
from rag_backend.api.storage import ProgressStore


def create_app(
    processed_dir: Path | None = None,
    db_path: Path | None = None,
    embedder: Any = None,
) -> FastAPI:
    app = FastAPI(title="UPMSP Class 12 RAG Mock Engine API", version="3.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.processed_dir = processed_dir or DEFAULT_PROCESSED_DIR
    app.state.progress_store = ProgressStore(db_path=db_path)
    app.state.embedder = embedder

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "service": "upmsp-rag-mock-engine", "version": "3.0.0"}

    app.include_router(mock_factory_router)
    app.include_router(mocks_router)
    app.include_router(progress_router)
    app.include_router(doubts_router)
    app.include_router(topics_router)
    return app


app = create_app()
