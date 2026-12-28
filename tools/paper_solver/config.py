"""Configuration and source registry loader for tools/paper_solver."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

import yaml
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES_YAML = REPO_ROOT / "content_pipeline" / "config" / "sources.yaml"
TMP_PAPERS_DIR = REPO_ROOT / "tmp_papers"
SOLVED_DIR = REPO_ROOT / "solved_papers"
STUDY_PACKS_DIR = REPO_ROOT / "mobile" / "assets" / "study_packs"
CHECKPOINT_FILE = TMP_PAPERS_DIR / "solver_checkpoint.json"


@dataclass(frozen=True)
class PaperSource:
    subject: str
    year: str
    set_code: str
    url: str
    filename: str

    @property
    def key(self) -> str:
        return f"{self.subject}::{self.year}::{self.set_code}::{self.filename}"


def get_gemini_api_key() -> str:
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)
    return os.environ.get("GEMINI_API_KEY", "").strip()


def load_paper_sources(subject_filter: str = "all", set_filter: str | None = None) -> List[PaperSource]:
    data = yaml.safe_load(SOURCES_YAML.read_text(encoding="utf-8"))
    target_subj = subject_filter.strip().lower()
    target_set = set_filter.strip().lower().replace(" ", "").replace("-", "") if set_filter else None
    results: List[PaperSource] = []
    for subj, entries in (data.get("subjects") or {}).items():
        if target_subj != "all" and target_subj not in subj.lower():
            continue
        for e in entries or []:
            set_code = str(e.get("set", "all"))
            fname = str(e.get("filename") or f"{e.get('year', '0000')}_{set_code}.pdf")
            if target_set:
                hay = f"{set_code}{fname}".lower().replace("-", "").replace("_", "")
                if target_set not in hay:
                    continue
            results.append(
                PaperSource(
                    subject=subj,
                    year=str(e.get("year", "unknown")),
                    set_code=set_code,
                    url=str(e["url"]),
                    filename=fname,
                )
            )
    return results
