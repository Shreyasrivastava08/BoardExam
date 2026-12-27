"""Bundle normalized NotebookLM artifacts into mobile/assets/study_packs/."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from content_pipeline import DEFAULT_EXPORTS_DIR, DEFAULT_MOBILE_PACKS_DIR
from content_pipeline.bundlers.pack_normalizers import (
    normalize_flashcards,
    normalize_mcqs,
    normalize_mindmap,
    normalize_topic_frequency,
)
from content_pipeline.config.registry import SubjectRegistry, load_registry
from content_pipeline.utils.state_store import save_json, utc_now_iso

NORMALIZER_SPECS = [
    ("quiz.json", "mcqs.json", "mcqs", normalize_mcqs, "items"),
    ("flashcards.json", "flashcards.json", "flashcards", normalize_flashcards, "items"),
    ("mindmap.json", "mindmap.json", "mindmap", normalize_mindmap, None),
    ("data.csv", "topic_frequency.json", "topic_frequency", normalize_topic_frequency, "rows"),
]


def _default_payload(subject_id: str, key: str) -> Dict[str, Any]:
    ts = utc_now_iso()
    if key == "mindmap":
        return {"subject": subject_id, "generated_at": ts, "title": subject_id, "root": {"id": "root", "label": subject_id, "children": []}}
    if key == "topic_frequency":
        return {"subject": subject_id, "generated_at": ts, "rows": []}
    return {"subject": subject_id, "generated_at": ts, "items": []}


def bundle_subject_pack(
    subject_id: str,
    subject_code: str,
    subject_name: str,
    exports_dir: Path,
    mobile_packs_dir: Path,
) -> Dict[str, Any]:
    src_dir = exports_dir / subject_id / "artifacts"
    dest_dir = mobile_packs_dir / subject_id
    dest_dir.mkdir(parents=True, exist_ok=True)
    files_map: Dict[str, str] = {}
    counts: Dict[str, int] = {}
    for src_name, dest_name, key, fn, count_field in NORMALIZER_SPECS:
        src_path = src_dir / src_name
        payload = fn(subject_id, src_path) if src_path.exists() else _default_payload(subject_id, key)
        save_json(dest_dir / dest_name, payload)
        files_map[key] = f"{subject_id}/{dest_name}"
        if count_field:
            counts[key] = len(payload.get(count_field, []))
    return {
        "id": subject_id,
        "code": subject_code,
        "name": subject_name,
        "files": files_map,
        "counts": counts,
    }


def bundle_mobile_packs(
    exports_dir: Path | None = None,
    mobile_packs_dir: Path | None = None,
    subject_id: str | None = None,
    registry: SubjectRegistry | None = None,
) -> Dict[str, Any]:
    reg = registry or load_registry()
    exp_root = exports_dir or DEFAULT_EXPORTS_DIR
    mob_root = mobile_packs_dir or DEFAULT_MOBILE_PACKS_DIR
    mob_root.mkdir(parents=True, exist_ok=True)
    entries: List[Dict[str, Any]] = []
    for subj in reg.filter_subjects(subject_id):
        entries.append(
            bundle_subject_pack(subj.id, subj.code, subj.name, exp_root, mob_root)
        )
    manifest = {
        "schema_version": "1.0",
        "generated_at": utc_now_iso(),
        "subjects": entries,
    }
    save_json(mob_root / "manifest.json", manifest)
    return manifest
