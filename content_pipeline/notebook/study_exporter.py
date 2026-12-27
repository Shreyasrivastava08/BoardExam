"""Quota-resilient NotebookLM Studio exporter with checkpoint/resume state."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from content_pipeline import DEFAULT_EXPORTS_DIR, DEFAULT_STATE_DIR
from content_pipeline.config.registry import SubjectConfig
from content_pipeline.utils.state_store import load_state_map, save_state_map, utc_now_iso

EXPORT_STATE_FILE = "export_state.json"
VALID_ARTIFACT_TYPES = ("quiz", "flashcards", "mindmap", "table")
ARTIFACT_FILENAMES = {
    "quiz": "quiz.json",
    "flashcards": "flashcards.json",
    "mindmap": "mindmap.json",
    "table": "data.csv",
}


def checkpoint_key(subject_id: str, artifact_type: str, unit_key: str = "all") -> str:
    return f"{subject_id}::{artifact_type}::{unit_key}"


async def _generate_and_download(
    client: Any, notebook_id: str, artifact_type: str, output_path: Path, instructions: str
) -> str:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if artifact_type == "quiz":
        status = await client.artifacts.generate_quiz(notebook_id, instructions=instructions)
        await client.artifacts.wait_for_completion(notebook_id, status.task_id)
        return await client.artifacts.download_quiz(notebook_id, str(output_path), output_format="json")
    if artifact_type == "flashcards":
        status = await client.artifacts.generate_flashcards(notebook_id, instructions=instructions)
        await client.artifacts.wait_for_completion(notebook_id, status.task_id)
        return await client.artifacts.download_flashcards(notebook_id, str(output_path), output_format="json")
    if artifact_type == "mindmap":
        await client.artifacts.generate_mind_map(notebook_id, instructions=instructions)
        return await client.artifacts.download_mind_map(notebook_id, str(output_path))
    if artifact_type == "table":
        status = await client.artifacts.generate_data_table(notebook_id, instructions=instructions)
        await client.artifacts.wait_for_completion(notebook_id, status.task_id)
        return await client.artifacts.download_data_table(notebook_id, str(output_path))
    raise ValueError(f"Unsupported artifact type: {artifact_type}")


async def export_subject_artifacts(
    client: Any,
    subject: SubjectConfig,
    notebook_id: str,
    artifact_types: List[str],
    state_dir: Path | None = None,
    exports_dir: Path | None = None,
    limit: int | None = None,
    unit_key: str = "all",
    force: bool = False,
) -> Dict[str, List[str]]:
    sdir = state_dir or DEFAULT_STATE_DIR
    edir = (exports_dir or DEFAULT_EXPORTS_DIR) / subject.id / "artifacts"
    state = load_state_map(sdir, EXPORT_STATE_FILE)
    summary: Dict[str, List[str]] = {"exported": [], "skipped_done": [], "deferred_limit": []}
    executed = 0
    for art in artifact_types:
        if art not in VALID_ARTIFACT_TYPES:
            raise ValueError(f"Unknown export type '{art}'. Choose from {VALID_ARTIFACT_TYPES}")
        key = checkpoint_key(subject.id, art, unit_key)
        if not force and state.get(key, {}).get("status") == "completed":
            summary["skipped_done"].append(key)
            continue
        if limit is not None and executed >= limit:
            summary["deferred_limit"].append(key)
            continue
        dest = edir / ARTIFACT_FILENAMES[art]
        prompt = f"Generate UPMSP Class 12 {subject.name} ({subject.code}) exam-focused {art}."
        await _generate_and_download(client, notebook_id, art, dest, prompt)
        state[key] = {"status": "completed", "output_path": str(dest), "updated_at": utc_now_iso()}
        save_state_map(sdir, EXPORT_STATE_FILE, state)
        summary["exported"].append(key)
        executed += 1
    return summary
