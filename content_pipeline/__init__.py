"""UPMSP Class 12 Cloud-Only NotebookLM & Offline Study Pack Pipeline."""

from pathlib import Path

PIPELINE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PIPELINE_ROOT.parent
DEFAULT_CONFIG_PATH = PIPELINE_ROOT / "config" / "subjects.yaml"
DEFAULT_SOURCES_PATH = PIPELINE_ROOT / "config" / "sources.yaml"
DEFAULT_TMP_PDF_DIR = Path("/tmp/upmsp_pdfs")
DEFAULT_STATE_DIR = PIPELINE_ROOT / "state"
DEFAULT_EXPORTS_DIR = PIPELINE_ROOT / "exports"
DEFAULT_MOBILE_PACKS_DIR = REPO_ROOT / "mobile" / "assets" / "study_packs"
