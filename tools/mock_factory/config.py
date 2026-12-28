"""Paths, profiles, and blueprint helpers for tools/mock_factory."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

from rag_backend.config.blueprints import SubjectBlueprint, load_blueprints

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES_YAML = REPO_ROOT / "content_pipeline" / "config" / "sources.yaml"
TMP_PAPERS_DIR = REPO_ROOT / "tmp_papers"
CORPUS_DIR = REPO_ROOT / "rag_backend" / "data" / "corpus"
CORPUS_CHECKPOINT = TMP_PAPERS_DIR / "corpus_checkpoint.json"
MOCK_BANKS_DIR = REPO_ROOT / "mobile" / "assets" / "mock_banks"
STUDY_PACKS_DIR = REPO_ROOT / "mobile" / "assets" / "study_packs"
GENERATED_MOCKS_DIR = REPO_ROOT / "generated_mocks"

ALL_SUBJECT_IDS: List[str] = [
    "151-Physics",
    "152-Chemistry",
    "153-Biology",
    "131-Math",
    "117-English",
    "101-Hindi",
]

MOCK_PROFILES: List[str] = [
    "pyq_grounded",
    "balanced_rag",
    "rag_fresh",
    "high_yield",
    "challenge",
]


def get_gemini_api_key() -> str:
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)
    return os.environ.get("GEMINI_API_KEY", "").strip()


def load_subject_blueprints() -> Dict[str, SubjectBlueprint]:
    reg = load_blueprints()
    return {sid: reg.get_subject(sid) for sid in ALL_SUBJECT_IDS}
