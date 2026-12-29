"""Paths, 10 Hindi profiles, and 70-mark blueprint helpers for tools/mock_factory."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

from rag_backend.config.blueprints import SubjectBlueprint, load_scaled_70_blueprints

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES_YAML = REPO_ROOT / "content_pipeline" / "config" / "sources.yaml"
TMP_PAPERS_DIR = REPO_ROOT / "tmp_papers"
REAL_HI_CACHE = TMP_PAPERS_DIR / "real_hi_cache.json"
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
    "ncert_concept",
    "numerical_grammar",
    "diagram_equation",
    "mixed_revision",
    "grand_final",
]

PROFILE_LABELS_HI: Dict[str, str] = {
    "pyq_grounded": "विगत वर्षों के प्रश्न आधारित",
    "balanced_rag": "PYQ + नए RAG प्रश्न",
    "rag_fresh": "नए RAG प्रश्न — बदली संख्याएँ",
    "high_yield": "सर्वाधिक दोहराए जाने वाले अध्याय",
    "challenge": "कठिन स्तर / संख्यात्मक",
    "ncert_concept": "संकल्पना व परिभाषा विशेष",
    "numerical_grammar": "संख्यात्मक / व्युत्पत्ति / व्याकरण विशेष",
    "diagram_equation": "आरेख / समीकरण / निगमन विशेष",
    "mixed_revision": "संपूर्ण पाठ्यक्रम पुनरावृत्ति",
    "grand_final": "फ़ाइनल बोर्ड मॉडल पेपर",
}


def get_gemini_api_key() -> str:
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)
    return os.environ.get("GEMINI_API_KEY", "").strip()


def load_subject_blueprints() -> Dict[str, SubjectBlueprint]:
    reg = load_scaled_70_blueprints()
    return {sid: reg.get_subject(sid) for sid in ALL_SUBJECT_IDS}
