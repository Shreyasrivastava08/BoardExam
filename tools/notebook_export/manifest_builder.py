"""Manifest builders for artifacts_manifest.json and audio_manifest.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import ARTIFACT_SPECS, SUBJECTS, ArtifactSpec, SubjectConfig
from .size_guard import DEFAULT_MAX_ASSET_MB, BudgetReport, assign_delivery


def expected_relative_path(subject: SubjectConfig, spec: ArtifactSpec) -> str:
    """Return POSIX-style path relative to mobile/assets/."""
    filename = f"{subject.code}_{spec.filename_suffix}"
    return f"{spec.folder}/{subject.code}/{filename}"


def build_artifacts_manifest(
    assets_root: Path,
    subjects: list[SubjectConfig] | None = None,
    artifacts: list[ArtifactSpec] | None = None,
    max_asset_mb: float = DEFAULT_MAX_ASSET_MB,
) -> tuple[list[dict[str, Any]], BudgetReport]:
    """Scan assets_root and build normalized artifact manifest entries."""
    selected_subjects = subjects if subjects is not None else list(SUBJECTS.values())
    selected_artifacts = artifacts if artifacts is not None else list(ARTIFACT_SPECS.values())

    entries: list[dict[str, Any]] = []
    for subject in selected_subjects:
        for spec in selected_artifacts:
            rel_path = expected_relative_path(subject, spec)
            disk_path = assets_root / rel_path
            if disk_path.is_file() and disk_path.stat().st_size > 0:
                status = "ready"
                size_bytes = disk_path.stat().st_size
            else:
                status = "pending_export"
                size_bytes = 0

            entries.append(
                {
                    "id": f"{subject.code}_{spec.artifact_type}",
                    "subject": subject.code,
                    "artifactType": spec.artifact_type,
                    "titleHi": f"{subject.title_hi} - {spec.title_suffix_hi}",
                    "status": status,
                    "delivery": spec.default_delivery,
                    "localPath": rel_path,
                    "sizeBytes": size_bytes,
                    "ncertVerifyNote": spec.ncert_verify_note,
                }
            )

    return assign_delivery(entries, max_asset_mb=max_asset_mb)


def update_audio_manifest(audio_manifest_path: Path) -> list[dict[str, Any]]:
    """Preserve existing audio_manifest.json entries and ensure ncertVerifyNote=True."""
    if not audio_manifest_path.is_file():
        return []

    raw = json.loads(audio_manifest_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError(f"Expected JSON list in {audio_manifest_path}")

    updated: list[dict[str, Any]] = []
    for entry in raw:
        item = dict(entry)
        item["ncertVerifyNote"] = True
        updated.append(item)
    return updated


def write_json(path: Path, payload: Any) -> None:
    """Write UTF-8 JSON with consistent formatting and trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
