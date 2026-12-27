"""Scaffold local raw PDF drop-in folders and naming guide."""

from __future__ import annotations

from pathlib import Path
from typing import List

from content_pipeline import DEFAULT_RAW_DIR
from content_pipeline.config.registry import SubjectRegistry, load_registry


def _build_readme(registry: SubjectRegistry) -> str:
    rows = "\n".join(
        f"| `{s.id}` | `{s.code}` | `{s.set_prefix}` | "
        f"`2025_set{s.set_prefix}GA_pyq.pdf` |"
        for s in registry.subjects
    )
    cats = ", ".join(f"`{c}/`" for c in registry.source_categories)
    sets = ", ".join(registry.paper_sets)
    return f"""# Raw PDF Drop-In Workspace (UPMSP Class {registry.class_level} {registry.version})

Place downloaded PDFs inside the matching subject and category subfolder ({cats}).
This entire directory is gitignored so copyrighted/raw PDFs are never committed.

## Naming Convention
- **Syllabus**: `syllabus_2026_27.pdf`
- **Model papers**: `2026_model_paper_set1.pdf`
- **PYQs**: `<year>_set<prefix><set>_pyq.pdf` (e.g., `2025_set346GA_pyq.pdf`)
- **Regional sets**: {sets}

## Subjects
| Folder | Code | Set Prefix | Example PYQ Filename |
| --- | --- | --- | --- |
{rows}

## Preflight Limits
- Max file size: **{int(registry.limits.max_file_mb)} MB**
- Max sources per subject notebook: **{registry.limits.max_sources_per_notebook}**
- PDFs must be **unencrypted** and contain selectable text (OCR scanned PDFs first).
"""


def scaffold_workspace(
    raw_dir: Path | None = None,
    registry: SubjectRegistry | None = None,
) -> List[Path]:
    reg = registry or load_registry()
    root = raw_dir or DEFAULT_RAW_DIR
    created: List[Path] = []
    root.mkdir(parents=True, exist_ok=True)
    for subject in reg.subjects:
        for category in reg.source_categories:
            folder = root / subject.id / category
            folder.mkdir(parents=True, exist_ok=True)
            created.append(folder)
    readme = root / "README.md"
    readme.write_text(_build_readme(reg), encoding="utf-8")
    created.append(readme)
    return created
