"""Export curated banks, 2027 rankings, and offline mock papers for Expo APK."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR, DEFAULT_PROCESSED_DIR
from rag_backend.stage4_mock_engine.schemas import MockPaper


def export_subject_mocks(
    subject_id: str,
    mocks: List[MockPaper],
    rankings: List[Dict[str, Any]] | None = None,
    mobile_mocks_dir: Path | None = None,
    processed_dir: Path | None = None,
) -> Path:
    mob_root = mobile_mocks_dir or DEFAULT_MOBILE_MOCKS_DIR
    subj_dir = mob_root / subject_id
    subj_dir.mkdir(parents=True, exist_ok=True)
    mock_files: List[str] = []
    for idx, paper in enumerate(mocks, start=1):
        fname = f"mock_{idx:02d}.json"
        (subj_dir / fname).write_text(paper.model_dump_json(indent=2), encoding="utf-8")
        mock_files.append(f"{subject_id}/{fname}")

    if rankings is not None:
        (subj_dir / "high_probability_2027.json").write_text(
            json.dumps({"subject": subject_id, "rankings": rankings}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        proc = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id
        proc.mkdir(parents=True, exist_ok=True)
        (proc / "high_probability_2027.json").write_text(
            json.dumps({"subject": subject_id, "rankings": rankings}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    manifest_path = mob_root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"subjects": {}}
    manifest.setdefault("subjects", {})[subject_id] = {
        "mocks": mock_files,
        "high_probability": f"{subject_id}/high_probability_2027.json",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest_path
