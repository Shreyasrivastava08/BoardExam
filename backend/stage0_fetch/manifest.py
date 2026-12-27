"""Download manifest tracker and PyMuPDF integrity/encryption validator."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pymupdf as fitz

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "data" / "fetch_manifest.json"


def verify_pdf_readable(pdf_path: Path) -> tuple[bool, str]:
    """Return (ok, reason) verifying PDF opens and is not encrypted/copy-locked."""
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        return False, "missing or empty file"
    try:
        with fitz.open(pdf_path) as doc:
            if doc.is_encrypted or doc.needs_pass:
                return False, "encrypted or password-protected"
            if len(doc) == 0:
                return False, "zero pages"
            perms = doc.permissions
            if perms is not None and not (perms & fitz.PDF_PERM_COPY):
                return False, "copy-protected (PDF_PERM_COPY disabled)"
    except Exception as exc:
        return False, f"corrupt PDF: {exc}"
    return True, "ok"


class FetchManifest:
    """Persists downloaded URLs and local paths in data/fetch_manifest.json."""

    def __init__(self, path: Path = MANIFEST_PATH) -> None:
        self.path = path
        self.entries: dict[str, dict] = {}
        self.load()

    def load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.entries = data.get("files", {}) if isinstance(data, dict) else {}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"files": self.entries}
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def has_url(self, url: str) -> bool:
        entry = self.entries.get(url)
        if not entry:
            return False
        local_path = Path(entry.get("local_path", ""))
        return local_path.exists() and entry.get("verified", False)

    def record(
        self,
        url: str,
        local_path: Path,
        source: str,
        subject: str,
        verified: bool,
        note: str = "ok",
    ) -> None:
        self.entries[url] = {
            "local_path": str(local_path.resolve()),
            "source": source,
            "subject": subject,
            "verified": verified,
            "note": note,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        self.save()
