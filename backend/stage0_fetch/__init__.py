"""Stage 0: 3-tier automated UP Board paper fetcher and optional NotebookLM sync."""

from backend.stage0_fetch.browser_fetcher import fetch_with_browser
from backend.stage0_fetch.direct_fetcher import download_pdf, fetch_direct_portal
from backend.stage0_fetch.manifest import FetchManifest, verify_pdf_readable
from backend.stage0_fetch.notebook_sync import sync_subject_notebook
from backend.stage0_fetch.sample_generator import generate_mock_pdf, generate_mock_physics_pdf

__all__ = [
    "FetchManifest",
    "download_pdf",
    "fetch_direct_portal",
    "fetch_with_browser",
    "generate_mock_pdf",
    "generate_mock_physics_pdf",
    "sync_subject_notebook",
    "verify_pdf_readable",
]
