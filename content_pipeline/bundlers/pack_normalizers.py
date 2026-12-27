"""Normalize raw NotebookLM JSON/CSV exports into uniform offline schemas."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from content_pipeline.utils.state_store import utc_now_iso


def normalize_mcqs(subject_id: str, raw_path: Path) -> Dict[str, Any]:
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    source_items = raw.get("questions", raw.get("items", raw if isinstance(raw, list) else []))
    items: List[Dict[str, Any]] = []
    for idx, q in enumerate(source_items, start=1):
        opts = q.get("answerOptions") or q.get("options") or []
        norm_opts: List[str] = []
        answer_index = int(q.get("answer_index", 0))
        for opt_i, opt in enumerate(opts):
            if isinstance(opt, dict):
                norm_opts.append(str(opt.get("text", "")))
                if opt.get("isCorrect"):
                    answer_index = opt_i
            else:
                norm_opts.append(str(opt))
        items.append({
            "id": str(q.get("id") or f"{subject_id}-mcq-{idx:03d}"),
            "unit": str(q.get("unit") or "General"),
            "question": str(q.get("question") or q.get("prompt") or ""),
            "options": norm_opts,
            "answer_index": answer_index,
            "explanation": str(q.get("explanation") or q.get("hint") or ""),
            "citation": str(q.get("citation") or ""),
        })
    return {"subject": subject_id, "generated_at": utc_now_iso(), "items": items}


def normalize_flashcards(subject_id: str, raw_path: Path) -> Dict[str, Any]:
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    source_items = raw.get("cards", raw.get("items", raw if isinstance(raw, list) else []))
    items: List[Dict[str, Any]] = []
    for idx, card in enumerate(source_items, start=1):
        items.append({
            "id": str(card.get("id") or f"{subject_id}-card-{idx:03d}"),
            "unit": str(card.get("unit") or "General"),
            "front": str(card.get("front") or card.get("question") or ""),
            "back": str(card.get("back") or card.get("answer") or ""),
            "citation": str(card.get("citation") or ""),
        })
    return {"subject": subject_id, "generated_at": utc_now_iso(), "items": items}


def _norm_node(node: Dict[str, Any], prefix: str) -> Dict[str, Any]:
    children = node.get("children") or []
    return {
        "id": str(node.get("id") or prefix),
        "label": str(node.get("label") or node.get("name") or node.get("title") or "Topic"),
        "children": [_norm_node(c, f"{prefix}.{i}") for i, c in enumerate(children, start=1)],
    }


def normalize_mindmap(subject_id: str, raw_path: Path) -> Dict[str, Any]:
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    root = raw.get("root", raw) if isinstance(raw, dict) else {"label": subject_id, "children": []}
    return {
        "subject": subject_id,
        "generated_at": utc_now_iso(),
        "title": str(raw.get("title") or subject_id) if isinstance(raw, dict) else subject_id,
        "root": _norm_node(root, "root"),
    }


def normalize_topic_frequency(subject_id: str, csv_path: Path) -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for raw in csv.DictReader(fh):
            years = [y.strip() for y in str(raw.get("years", "")).split(";") if y.strip()]
            sets = [s.strip() for s in str(raw.get("sets", "")).split(";") if s.strip()]
            freq_val = raw.get("frequency") or raw.get("count") or "0"
            rows.append({
                "topic": str(raw.get("topic") or raw.get("Topic") or "").strip(),
                "unit": str(raw.get("unit") or raw.get("Unit") or "General").strip(),
                "frequency": int(float(freq_val)) if str(freq_val).strip() else 0,
                "years": years,
                "sets": sets,
                "notes": str(raw.get("notes") or "").strip(),
            })
    return {"subject": subject_id, "generated_at": utc_now_iso(), "rows": rows}
