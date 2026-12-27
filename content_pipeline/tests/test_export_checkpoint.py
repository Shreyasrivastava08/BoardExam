"""Tests for quota checkpoint/resume export behavior with --limit."""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

from content_pipeline.config.registry import load_registry
from content_pipeline.notebook.study_exporter import export_subject_artifacts


class FakeArtifacts:
    def __init__(self) -> None:
        self.calls: list[str] = []

    async def generate_quiz(self, nb_id: str, instructions: str = ""):
        self.calls.append("generate_quiz")
        return SimpleNamespace(task_id="t1")

    async def generate_flashcards(self, nb_id: str, instructions: str = ""):
        self.calls.append("generate_flashcards")
        return SimpleNamespace(task_id="t2")

    async def generate_mind_map(self, nb_id: str, instructions: str = ""):
        self.calls.append("generate_mind_map")
        return SimpleNamespace(mind_map={"title": "Physics"})

    async def generate_data_table(self, nb_id: str, instructions: str = ""):
        self.calls.append("generate_data_table")
        return SimpleNamespace(task_id="t4")

    async def wait_for_completion(self, nb_id: str, task_id: str):
        return SimpleNamespace(is_complete=True)

    async def download_quiz(self, nb_id: str, out: str, output_format: str = "json"):
        Path(out).write_text('{"questions": []}', encoding="utf-8")
        return out

    async def download_flashcards(self, nb_id: str, out: str, output_format: str = "json"):
        Path(out).write_text('{"cards": []}', encoding="utf-8")
        return out

    async def download_mind_map(self, nb_id: str, out: str):
        Path(out).write_text('{"title": "Physics", "root": {"label": "Root"}}', encoding="utf-8")
        return out

    async def download_data_table(self, nb_id: str, out: str):
        Path(out).write_text("topic,unit,frequency,years,sets\n", encoding="utf-8")
        return out


class FakeClient:
    def __init__(self) -> None:
        self.artifacts = FakeArtifacts()


def test_export_respects_limit_and_resumes(tmp_path: Path) -> None:
    subj = load_registry().get_subject("151-Physics")
    state = tmp_path / "state"
    exports = tmp_path / "exports"
    client = FakeClient()
    all_types = ["quiz", "flashcards", "mindmap", "table"]
    run1 = asyncio.run(
        export_subject_artifacts(client, subj, "nb-1", all_types, state_dir=state, exports_dir=exports, limit=2)
    )
    assert len(run1["exported"]) == 2
    assert len(run1["deferred_limit"]) == 2
    run2 = asyncio.run(
        export_subject_artifacts(client, subj, "nb-1", all_types, state_dir=state, exports_dir=exports, limit=2)
    )
    assert len(run2["skipped_done"]) == 2
    assert len(run2["exported"]) == 2
    assert len(run2["deferred_limit"]) == 0
    assert len(client.artifacts.calls) == 4
