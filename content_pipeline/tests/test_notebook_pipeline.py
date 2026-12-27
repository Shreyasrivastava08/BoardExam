"""Tests for idempotent notebook creation, SHA-256 dedupe, auth hydration, and fetcher."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from content_pipeline.collectors.upmsp_fetcher import _normalize_url, download_pdf
from content_pipeline.config.registry import load_registry
from content_pipeline.notebook.auth import hydrated_auth_file
from content_pipeline.notebook.notebook_manager import ensure_subject_notebook
from content_pipeline.notebook.source_uploader import upload_subject_sources
from content_pipeline.validators.pdf_validator import validate_workspace


class FakeNotebooks:
    def __init__(self) -> None:
        self.calls = 0

    async def create(self, title: str):
        self.calls += 1
        return SimpleNamespace(id=f"nb-{self.calls}", title=title)


class FakeSources:
    def __init__(self) -> None:
        self.uploaded = []

    async def add_file(self, notebook_id: str, path: Path, wait: bool = False):
        self.uploaded.append((notebook_id, Path(path).name, wait))
        return SimpleNamespace(id=f"src-{len(self.uploaded)}")


class FakeClient:
    def __init__(self) -> None:
        self.notebooks = FakeNotebooks()
        self.sources = FakeSources()


def test_idempotent_notebook_creation(tmp_path: Path) -> None:
    reg = load_registry()
    subj = reg.get_subject("151-Physics")
    client = FakeClient()
    state = tmp_path / "state"
    first = asyncio.run(ensure_subject_notebook(client, subj, reg, state_dir=state))
    second = asyncio.run(ensure_subject_notebook(client, subj, reg, state_dir=state))
    assert first["action"] == "created"
    assert second["action"] == "reused"
    assert first["notebook_id"] == second["notebook_id"]
    assert client.notebooks.calls == 1


def test_sha256_dedupe_skips_duplicate_uploads(tmp_path: Path, make_valid_pdf) -> None:
    raw, state = tmp_path / "raw", tmp_path / "state"
    folder = raw / "151-Physics" / "pyqs"
    src = make_valid_pdf("2025_set346GA_pyq.pdf", text="Unique Physics PYQ", folder=folder)
    (folder / "2025_copy.pdf").write_bytes(src.read_bytes())
    reg = load_registry()
    subj = reg.get_subject("151-Physics")
    validate_workspace(raw_dir=raw, state_dir=state, subject_id="151-Physics", registry=reg)
    client = FakeClient()
    res1 = asyncio.run(upload_subject_sources(client, subj, "nb-1", state_dir=state))
    res2 = asyncio.run(upload_subject_sources(client, subj, "nb-1", state_dir=state))
    assert len(res1["uploaded"]) == 1
    assert len(res1["skipped_duplicate"]) == 1
    assert len(res2["uploaded"]) == 0
    assert len(client.sources.uploaded) == 1


def test_hydrated_auth_file_creates_and_cleans_temp_file(monkeypatch) -> None:
    payload = json.dumps({"cookies": [], "origins": []})
    monkeypatch.setenv("NOTEBOOKLM_AUTH_JSON", payload)
    with hydrated_auth_file() as path:
        assert path.exists()
        assert path.read_text(encoding="utf-8") == payload
        saved = path
    assert not saved.exists()


def test_fetcher_gdrive_normalize_and_mocked_download(tmp_path: Path) -> None:
    url = "https://drive.google.com/file/d/ABC123/view?usp=sharing"
    assert _normalize_url(url) == "https://drive.google.com/uc?export=download&id=ABC123"
    fake_resp = SimpleNamespace(
        raise_for_status=lambda: None,
        iter_content=lambda chunk_size=1024: iter([b"%PDF-1.4\ncontent"]),
    )
    dest = tmp_path / "paper.pdf"
    with patch("content_pipeline.collectors.upmsp_fetcher.requests.get", return_value=fake_resp):
        assert download_pdf("https://upmsp.edu.in/test.pdf", dest) is True
    assert dest.read_bytes().startswith(b"%PDF")
