"""Export lean mobile JSON mocks, catalog.json, study packs, and MD booklets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.mock_factory.config import GENERATED_MOCKS_DIR, MOCK_BANKS_DIR, STUDY_PACKS_DIR


def _render_mock_md(mock: Dict[str, Any]) -> str:
    mode_label = "बोर्ड पैटर्न (70)" if mock.get("blueprint_mode") == "official_70" else "प्रैक्टिस पैटर्न (70)"
    lines = [
        f"# {mock['title']}",
        "",
        f"- **पूर्णांक**: {mock['total_marks']} ({mode_label}) | **समय**: {mock['duration_min']} मिनट ({mock['reading_min']} मिनट पढ़ने के लिए)",
        f"- **प्रोफ़ाइल**: `{mock['profile']}` | **कुल प्रश्न**: {mock['question_count']}",
        "",
        "## प्रश्न-पत्र",
        "",
    ]
    ans_lines = ["", "---", "", "## संपूर्ण उत्तर कुंजी एवं चरणबद्ध हल", ""]
    for sec in mock["sections"]:
        lines.append(f"### खंड {sec['code']}: {sec['title']} ({sec['total_marks']} अंक)")
        ans_lines.append(f"### खंड {sec['code']}")
        for idx, q in enumerate(sec["questions"], start=1):
            lines.append(f"**{sec['code']}{idx}.** {q['question_text']} `[{q['marks']} अंक]`")
            ans_lines.append(f"**{sec['code']}{idx}.** {q['correct_answer']}")
            for si, st in enumerate(q.get("solution_steps", []), start=1):
                ans_lines.append(f"{si}. {st}")
            ans_lines.append("")
        for slot in sec["or_slots"]:
            lines.append(f"**{sec['code']}{slot['slot_number']}.** {slot['primary']['question_text']} `[{slot['marks']} अंक]`")
            lines.append("*अथवा / OR*")
            lines.append(f"{slot['alternative']['question_text']} `[{slot['marks']} अंक]`")
            for lbl, q in (("विकल्प अ", slot["primary"]), ("अथवा — विकल्प ब", slot["alternative"])):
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
    idx_lines = ["# UPMSP Class 12 Generated Mock Booklets (60 Mocks, 70 Marks Each)", ""]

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
            idx_lines.append(f"- [{sid}/{md_name}]({sid}/{md_name}) — {mock['total_marks']} अंक ({mock['profile']})")
            catalog_entries.append({
                "mock_id": mock["mock_id"], "subject": sid, "title": mock["title"],
                "profile": mock["profile"], "profile_label_hi": mock.get("profile_label_hi", ""),
                "blueprint_mode": mock.get("blueprint_mode", "official_70"),
                "file": f"{sid}/{fname}",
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
    """Verify each study pack exists without injecting fake English wrapper prefixes."""
    root = packs_dir or STUDY_PACKS_DIR
    for path in sorted(root.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for bucket in ("mcqs", "flashcards", "descriptive"):
            data.setdefault(bucket, [])
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
