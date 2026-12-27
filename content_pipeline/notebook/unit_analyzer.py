"""Unit-by-unit cited analysis runner using Learning Guide-style prompts."""

from __future__ import annotations

from pathlib import Path
from typing import Any, List

from content_pipeline import DEFAULT_EXPORTS_DIR, DEFAULT_STATE_DIR
from content_pipeline.config.registry import SubjectConfig, UnitConfig
from content_pipeline.notebook.source_uploader import UPLOADED_STATE_FILE
from content_pipeline.utils.state_store import load_state_map


def select_unit_source_ids(
    subject_id: str, unit_number: int, state_dir: Path | None = None
) -> List[str]:
    sdir = state_dir or DEFAULT_STATE_DIR
    subj_map = load_state_map(sdir, UPLOADED_STATE_FILE).get(subject_id, {})
    unit_tag = f"unit{unit_number}"
    selected: List[str] = []
    for meta in subj_map.values():
        cat = str(meta.get("category", "")).lower()
        name = str(meta.get("name", "")).lower()
        if cat in ("pyqs", "syllabus", "model_papers") or unit_tag in name or f"unit_{unit_number}" in name:
            selected.append(str(meta["source_id"]))
    return selected


def build_unit_prompt(subject: SubjectConfig, unit: UnitConfig) -> str:
    return (
        f"Subject: {subject.name} (UPMSP Class 12, code {subject.code}). "
        f"Focus strictly on Unit {unit.number}: {unit.title} ({unit.marks} marks).\n"
        f"From the past papers, which Unit {unit.number} topics were asked more than once? "
        "Give the year and paper set of each with citations.\n"
        "Then summarize: (1) highest-frequency concepts, (2) repeated numerical/diagram "
        "or long-answer patterns, and (3) a concise revision checklist with source citations."
    )


async def analyze_unit(
    client: Any,
    subject: SubjectConfig,
    unit: UnitConfig,
    notebook_id: str,
    state_dir: Path | None = None,
    exports_dir: Path | None = None,
) -> Path:
    source_ids = select_unit_source_ids(subject.id, unit.number, state_dir=state_dir)
    result = await client.chat.ask(
        notebook_id=notebook_id,
        question=build_unit_prompt(subject, unit),
        source_ids=source_ids or None,
    )
    out_dir = (exports_dir or DEFAULT_EXPORTS_DIR) / subject.id / "analysis"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"unit_{unit.number:02d}_{subject.slug}.md"
    citations = _format_citations(getattr(result, "references", []) or [])
    body = f"# {subject.name} — Unit {unit.number}: {unit.title}\n\n{result.answer}\n"
    if citations:
        body += f"\n## Citations\n{citations}\n"
    out_path.write_text(body, encoding="utf-8")
    return out_path


def _format_citations(references: List[Any]) -> str:
    return "\n".join(
        f"{idx}. `{getattr(ref, 'source_id', 'unknown')}` — "
        f"{(getattr(ref, 'cited_text', None) or str(ref))[:240]}"
        for idx, ref in enumerate(references, start=1)
    )
