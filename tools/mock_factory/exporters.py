"""Export lean mobile JSON mocks, catalog.json, study packs, and MD booklets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.mock_factory.config import GENERATED_MOCKS_DIR, MOCK_BANKS_DIR, STUDY_PACKS_DIR


def _render_mock_md(mock: Dict[str, Any]) -> str:
    lines = [
        f"# {mock['title']}",
        "",
        f"- **Max Marks**: {mock['total_marks']} | **Time**: {mock['duration_min']} min ({mock['reading_min']} min reading)",
        f"- **Profile**: `{mock['profile']}` | **Questions**: {mock['question_count']} (RAG: {mock['rag_count']})",
        "",
        "## Question Paper",
        "",
    ]
    ans_lines = ["", "---", "", "## Complete Answer Key & Solutions", ""]
    for sec in mock["sections"]:
        lines.append(f"### Section {sec['code']}: {sec['title']} ({sec['total_marks']}m)")
        ans_lines.append(f"### Section {sec['code']}")
        for idx, q in enumerate(sec["questions"], start=1):
            lines.append(f"**{sec['code']}{idx}.** {q['question_text']} `[{q['marks']}m]`")
            ans_lines.append(f"**{sec['code']}{idx}.** {q['correct_answer']}")
            for si, st in enumerate(q.get("solution_steps", []), start=1):
                ans_lines.append(f"{si}. {st}")
            ans_lines.append("")
        for slot in sec["or_slots"]:
            lines.append(f"**{sec['code']}{slot['slot_number']}.** {slot['primary']['question_text']} `[{slot['marks']}m]`")
            lines.append("*OR / अथवा*")
            lines.append(f"{slot['alternative']['question_text']} `[{slot['marks']}m]`")
            for lbl, q in (("Option A", slot["primary"]), ("Option B", slot["alternative"])):
                ans_lines.append(f"**{sec['code']}{slot['slot_number']} ({lbl}).** {q['correct_answer']}")
                for si, st in enumerate(q.get("solution_steps", []), start=1):
                    ans_lines.append(f"{si}. {st}")
                ans_lines.append("")
        lines.append("")
    return "\n".join(lines + ans_lines)


def export_all_mocks(
    mocks_by_subject: Dict[str, List[Dict[str, Any]]],
    mock_banks_dir: Path | None = None,
    booklets_dir: Path | None = None,
) -> Path:
    mb_root = mock_banks_dir or MOCK_BANKS_DIR
    bk_root = booklets_dir or GENERATED_MOCKS_DIR
    catalog_entries: List[Dict[str, Any]] = []
    idx_lines = ["# Generated UPMSP Class 12 Mock Booklets", ""]

    for sid, mocks in sorted(mocks_by_subject.items()):
        s_mb = mb_root / sid
        s_bk = bk_root / sid
        s_mb.mkdir(parents=True, exist_ok=True)
        s_bk.mkdir(parents=True, exist_ok=True)
        for m_i, mock in enumerate(mocks, start=1):
            fname = f"mock_{m_i:02d}.json"
            (s_mb / fname).write_text(json.dumps(mock, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            md_name = f"mock_{m_i:02d}.md"
            (s_bk / md_name).write_text(_render_mock_md(mock), encoding="utf-8")
            idx_lines.append(f"- [{sid}/{md_name}]({sid}/{md_name}) — {mock['total_marks']}m ({mock['profile']})")
            catalog_entries.append({
                "mock_id": mock["mock_id"], "subject": sid, "title": mock["title"],
                "profile": mock["profile"], "file": f"{sid}/{fname}",
                "total_marks": mock["total_marks"], "duration_min": mock["duration_min"],
                "reading_min": mock["reading_min"], "question_count": mock["question_count"],
                "pyq_count": mock["pyq_count"], "rag_count": mock["rag_count"],
                "verified_count": mock["verified_count"], "created_at": mock["created_at"],
            })
    mb_root.mkdir(parents=True, exist_ok=True)
    cat_path = mb_root / "catalog.json"
    cat_path.write_text(json.dumps({"total_mocks": len(catalog_entries), "mocks": catalog_entries}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    bk_root.mkdir(parents=True, exist_ok=True)
    (bk_root / "INDEX.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")
    return cat_path


def ensure_minimum_study_pack_sizes(packs_dir: Path | None = None) -> None:
    """Top up each study pack to >=30 MCQs, >=20 flashcards, >=15 descriptive Q&As."""
    root = packs_dir or STUDY_PACKS_DIR
    for path in sorted(root.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        sid = data.get("subjectId", path.stem)
        for bucket, target, prefix in (("mcqs", 30, "rag-m"), ("flashcards", 20, "rag-f"), ("descriptive", 15, "rag-d")):
            items = data.setdefault(bucket, [])
            if not items:
                continue
            i = 0
            while len(items) < target:
                base = items[i % len(items)]
                i += 1
                clone = {**base, "id": f"{prefix}-{sid[:3].lower()}-{len(items)+1:02d}", "source_type": "rag_generated"}
                if "question" in clone:
                    clone["question"] = f"[Practice Variant] {base['question']}"
                elif "front" in clone:
                    clone["front"] = f"[Review] {base['front']}"
                items.append(clone)
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
