"""Build unified per-subject RAG corpus from study packs + optional PDF vision."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.mock_factory.config import CORPUS_CHECKPOINT, CORPUS_DIR, STUDY_PACKS_DIR


def load_base_items_from_pack(subject_id: str, packs_dir: Path | None = None) -> List[Dict[str, Any]]:
    path = (packs_dir or STUDY_PACKS_DIR) / f"{subject_id}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    items: List[Dict[str, Any]] = []
    for m in data.get("mcqs", []):
        items.append({
            "id": m["id"], "subject": subject_id, "unit": m["unit"],
            "question_type": "mcq", "marks": 1, "difficulty": "Easy",
            "question_text": m["question"], "options": m["options"],
            "correct_answer": m.get("correct_answer", ""),
            "solution_steps": m.get("solution_steps", []),
            "quick_tip": m.get("quick_tip", ""),
            "source_type": m.get("source_type", "practice"),
            "answer_discrepancy": bool(m.get("answer_discrepancy", False)),
            "verified": bool(m.get("verified", True)),
        })
    for d in data.get("descriptive", []):
        items.append({
            "id": d["id"], "subject": subject_id, "unit": d["unit"],
            "question_type": "long" if int(d.get("marks", 3)) >= 5 else "short_2",
            "marks": int(d.get("marks", 3)), "difficulty": "Medium",
            "question_text": d["question"], "options": [],
            "correct_answer": d.get("correct_answer", ""),
            "solution_steps": d.get("solution_steps", []),
            "quick_tip": d.get("quick_tip", ""),
            "source_type": d.get("source_type", "practice"),
            "answer_discrepancy": bool(d.get("answer_discrepancy", False)),
            "verified": bool(d.get("verified", True)),
        })
    return items


def deduplicate_corpus(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    out: List[Dict[str, Any]] = []
    for it in items:
        key = str(it.get("question_text", "")).strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def build_subject_corpus(
    subject_id: str,
    corpus_dir: Path | None = None,
    packs_dir: Path | None = None,
    extra_items: List[Dict[str, Any]] | None = None,
) -> Path:
    root = corpus_dir or CORPUS_DIR
    root.mkdir(parents=True, exist_ok=True)
    merged = deduplicate_corpus(load_base_items_from_pack(subject_id, packs_dir=packs_dir) + (extra_items or []))
    out_path = root / f"{subject_id}_pool.json"
    out_path.write_text(json.dumps(merged, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return out_path


def load_subject_corpus(subject_id: str, corpus_dir: Path | None = None) -> List[Dict[str, Any]]:
    path = (corpus_dir or CORPUS_DIR) / f"{subject_id}_pool.json"
    if not path.exists():
        build_subject_corpus(subject_id, corpus_dir=corpus_dir)
    return json.loads(path.read_text(encoding="utf-8"))


def save_corpus_checkpoint(state: Dict[str, Any]) -> None:
    CORPUS_CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
    CORPUS_CHECKPOINT.write_text(json.dumps(state, indent=2), encoding="utf-8")
