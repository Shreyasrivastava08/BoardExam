"""SHA-256 deduplicated PDF uploader enforcing the 50-source-per-notebook cap."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from content_pipeline import DEFAULT_STATE_DIR
from content_pipeline.config.registry import SubjectConfig
from content_pipeline.utils.state_store import (
    load_json,
    load_state_map,
    save_state_map,
    sha256_file,
    utc_now_iso,
)
from content_pipeline.validators.pdf_validator import REPORT_FILE

UPLOADED_STATE_FILE = "uploaded_sources.json"


def load_validated_entries(subject_id: str, state_dir: Path) -> List[Dict[str, Any]]:
    report = load_json(state_dir / REPORT_FILE, default={})
    subj_info = report.get("subjects", {}).get(subject_id, {})
    return [f for f in subj_info.get("files", []) if f.get("ok")]


async def upload_subject_sources(
    client: Any | None,
    subject: SubjectConfig,
    notebook_id: str,
    state_dir: Path | None = None,
    max_sources: int = 50,
    dry_run: bool = False,
    limit: int | None = None,
) -> Dict[str, Any]:
    sdir = state_dir or DEFAULT_STATE_DIR
    all_state = load_state_map(sdir, UPLOADED_STATE_FILE)
    subj_map: Dict[str, Any] = all_state.setdefault(subject.id, {})
    candidates = load_validated_entries(subject.id, sdir)
    uploaded: List[str] = []
    skipped_dup: List[str] = []
    skipped_cap: List[str] = []
    for entry in candidates:
        path = Path(entry["path"])
        if not path.exists():
            continue
        digest = sha256_file(path)
        if digest in subj_map:
            skipped_dup.append(path.name)
            continue
        if len(subj_map) + len(uploaded) >= max_sources:
            skipped_cap.append(path.name)
            continue
        if limit is not None and len(uploaded) >= limit:
            break
        if dry_run:
            uploaded.append(f"[dry-run] {path.name}")
            continue
        src = await client.sources.add_file(notebook_id, path, wait=True)
        subj_map[digest] = {
            "source_id": str(src.id),
            "name": path.name,
            "category": entry.get("category", "pyqs"),
            "uploaded_at": utc_now_iso(),
        }
        uploaded.append(path.name)
        save_state_map(sdir, UPLOADED_STATE_FILE, all_state)
    return {
        "subject": subject.id,
        "uploaded": uploaded,
        "skipped_duplicate": skipped_dup,
        "skipped_cap": skipped_cap,
        "total_tracked": len(subj_map),
    }
