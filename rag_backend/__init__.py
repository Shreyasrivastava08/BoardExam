"""Phase 2 Cloud-Only RAG & Constraint-Based Mock Test Backend."""

from pathlib import Path

RAG_ROOT = Path(__file__).resolve().parent
REPO_ROOT = RAG_ROOT.parent
DEFAULT_BLUEPRINTS_PATH = RAG_ROOT / "config" / "blueprints.yaml"
DEFAULT_PROCESSED_DIR = RAG_ROOT / "data" / "processed"
DEFAULT_MOBILE_MOCKS_DIR = REPO_ROOT / "mobile" / "assets" / "mock_banks"
DEFAULT_TMP_PDF_DIR = Path("/tmp/upmsp_pdfs")
