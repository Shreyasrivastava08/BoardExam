"""Export per-set, per-subject, master Markdown books, INDEX.md, and study packs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.paper_solver.config import PaperSource, SOLVED_DIR, STUDY_PACKS_DIR


def _render_items_md(items: List[Dict[str, Any]]) -> List[str]:
    lines: List[str] = []
    for it in items:
        badge = "⚠️ DISCREPANCY" if it.get("answer_discrepancy") else ("✅ Verified" if it.get("verified") else "ℹ️ Review")
        lines.append(f"### Q{it.get('q_no', '?')} (Section {it.get('section', '-')}) — {badge}")
        lines.append(str(it.get("question_text", "")))
        for opt in it.get("options") or []:
            lines.append(f"- {opt}")
        lines.append(f"\n**Answer:** {it.get('correct_answer', '')}")
        lines.append("\n**Solution Steps:**")
        for idx, s in enumerate(it.get("solution_steps") or [], start=1):
            lines.append(f"{idx}. {s}")
        if it.get("quick_tip"):
            lines.append(f"\n*Quick Tip:* {it['quick_tip']}")
        if it.get("review_note"):
            lines.append(f"\n> **Review Note:** {it['review_note']}")
        lines.append("")
    return lines


def export_markdown_booklet(
    paper: PaperSource, items: List[Dict[str, Any]], solved_dir: Path | None = None
) -> Path:
    root = solved_dir or SOLVED_DIR
    out_dir = root / paper.subject
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_set = paper.set_code.replace(" ", "_")
    out_path = out_dir / f"{paper.year}_{safe_set}.md"
    disc = sum(1 for i in items if i.get("answer_discrepancy"))
    lines = [
        f"# {paper.subject} — {paper.year} Set {paper.set_code}",
        "",
        f"- **Source URL**: {paper.url}",
        f"- **Questions Solved**: {len(items)}",
        f"- **Discrepancies Flagged**: {disc}",
        "",
        *_render_items_md(items),
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
    rebuild_combined_books(root)
    return out_path


def rebuild_combined_books(solved_dir: Path | None = None) -> Path:
    root = solved_dir or SOLVED_DIR
    root.mkdir(parents=True, exist_ok=True)
    by_subject: Dict[str, List[Path]] = {}
    for md in sorted(root.rglob("*.md")):
        if md.parent == root:
            continue
        by_subject.setdefault(md.parent.name, []).append(md)

    master_lines = ["# UPMSP Class 12 — All Subjects Master Solved Book", ""]
    idx_lines = ["# Solved UPMSP Class 12 Papers Index", ""]
    for subj, files in sorted(by_subject.items()):
        subj_book = root / f"{subj}_ALL_SETS.md"
        subj_lines = [f"# {subj} — All Solved Sets", ""]
        for f in files:
            content = f.read_text(encoding="utf-8")
            subj_lines.extend([content, "---", ""])
            master_lines.extend([content, "---", ""])
            rel = f.relative_to(root).as_posix()
            flag = " *(contains flagged discrepancies)*" if "⚠️ DISCREPANCY" in content else ""
            idx_lines.append(f"- [{rel}]({rel}){flag}")
        subj_book.write_text("\n".join(subj_lines), encoding="utf-8")
        idx_lines.append(f"  - Combined: [{subj_book.name}]({subj_book.name})")
    (root / "ALL_SUBJECTS_MASTER_SOLVED.md").write_text("\n".join(master_lines), encoding="utf-8")
    idx_lines.insert(2, "- **Master Book**: [ALL_SUBJECTS_MASTER_SOLVED.md](ALL_SUBJECTS_MASTER_SOLVED.md)\n")
    idx_path = root / "INDEX.md"
    idx_path.write_text("\n".join(idx_lines) + "\n", encoding="utf-8")
    return idx_path


def merge_into_study_pack(
    subject_id: str, items: List[Dict[str, Any]], packs_dir: Path | None = None
) -> Path:
    root = packs_dir or STUDY_PACKS_DIR
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{subject_id}.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"subjectId": subject_id, "source": "pyq", "mcqs": [], "flashcards": [], "descriptive": []}
    seen_q = {q.get("question", q.get("text", "")).strip().lower() for q in data.get("mcqs", []) + data.get("descriptive", [])}
    for it in items:
        qtext = str(it.get("question_text", "")).strip()
        if not qtext or qtext.lower() in seen_q:
            continue
        seen_q.add(qtext.lower())
        base = {
            "unit": str(it.get("section") or "PYQ"),
            "correct_answer": str(it.get("correct_answer", "")),
            "solution_steps": it.get("solution_steps") or [],
            "quick_tip": str(it.get("quick_tip", "")),
            "source_type": str(it.get("source_type", "pyq")),
            "year": str(it.get("year", "")),
            "set_code": str(it.get("set_code", "")),
            "verified": bool(it.get("verified")),
        }
        opts = it.get("options") or []
        if len(opts) == 4:
            data.setdefault("mcqs", []).append({
                "id": f"pyq-{it.get('year')}-{it.get('set_code')}-{it.get('q_no')}",
                "question": qtext, "options": opts, "answer_index": 0,
                "explanation": " ".join(base["solution_steps"]), **base,
            })
        else:
            data.setdefault("descriptive", []).append({
                "id": f"pyq-d-{it.get('year')}-{it.get('set_code')}-{it.get('q_no')}",
                "marks": 3, "question": qtext, **base,
            })
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return path
