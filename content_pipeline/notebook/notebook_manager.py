"""Idempotent per-subject NotebookLM notebook manager (one notebook per subject)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from content_pipeline import DEFAULT_STATE_DIR
from content_pipeline.config.registry import SubjectConfig, SubjectRegistry, load_registry
from content_pipeline.utils.state_store import load_state_map, save_state_map, utc_now_iso

NOTEBOOKS_STATE_FILE = "notebooks.json"


def build_notebook_title(subject: SubjectConfig, registry: SubjectRegistry) -> str:
    return f"UPMSP {registry.version} Class {registry.class_level} - {subject.id}"


def load_notebook_map(state_dir: Path | None = None) -> Dict[str, Any]:
    return load_state_map(state_dir or DEFAULT_STATE_DIR, NOTEBOOKS_STATE_FILE)


async def ensure_subject_notebook(
    client: Any | None,
    subject: SubjectConfig,
    registry: SubjectRegistry,
    state_dir: Path | None = None,
    dry_run: bool = False,
) -> Dict[str, Any]:
    target_state = state_dir or DEFAULT_STATE_DIR
    notebooks = load_state_map(target_state, NOTEBOOKS_STATE_FILE)
    if subject.id in notebooks and notebooks[subject.id].get("notebook_id"):
        return {**notebooks[subject.id], "action": "reused"}
    title = build_notebook_title(subject, registry)
    if dry_run:
        return {"notebook_id": f"dry-run-{subject.id}", "title": title, "action": "would_create"}
    created = await client.notebooks.create(title)
    record = {
        "notebook_id": str(created.id),
        "title": title,
        "subject_code": subject.code,
        "created_at": utc_now_iso(),
    }
    notebooks[subject.id] = record
    save_state_map(target_state, NOTEBOOKS_STATE_FILE, notebooks)
    return {**record, "action": "created"}


async def sync_all_notebooks(
    client: Any | None,
    subject_id: str | None = None,
    state_dir: Path | None = None,
    registry: SubjectRegistry | None = None,
    dry_run: bool = False,
) -> Dict[str, Dict[str, Any]]:
    reg = registry or load_registry()
    summary: Dict[str, Dict[str, Any]] = {}
    for subj in reg.filter_subjects(subject_id):
        summary[subj.id] = await ensure_subject_notebook(
            client=client, subject=subj, registry=reg, state_dir=state_dir, dry_run=dry_run
        )
    return summary
