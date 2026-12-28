"""Download UPMSP PDFs into gitignored tmp_papers/ with retry and SHA-256 cache."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import requests

from tools.paper_solver.config import PaperSource, TMP_PAPERS_DIR

HEADERS = {"User-Agent": "BoardExamPaperSolver/1.0"}
CACHE_INDEX = TMP_PAPERS_DIR / "cache_index.json"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_paper_pdf(
    paper: PaperSource,
    cache_dir: Path | None = None,
    timeout: float = 30.0,
    retries: int = 2,
) -> Path:
    root = cache_dir or TMP_PAPERS_DIR
    dest = root / paper.subject / paper.filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    idx_file = root / "cache_index.json"
    idx = json.loads(idx_file.read_text(encoding="utf-8")) if idx_file.exists() else {}
    if dest.exists() and dest.stat().st_size > 1000 and idx.get(paper.key) == _sha256(dest):
        return dest

    last_err: Exception | None = None
    for attempt in range(1, retries + 2):
        try:
            resp = requests.get(paper.url, headers=HEADERS, timeout=timeout, stream=True)
            resp.raise_for_status()
            first = next(resp.iter_content(chunk_size=1024), b"")
            if not first.startswith(b"%PDF"):
                raise ValueError(f"URL did not return a PDF header: {paper.url}")
            with dest.open("wb") as fh:
                fh.write(first)
                for chunk in resp.iter_content(chunk_size=65536):
                    if chunk:
                        fh.write(chunk)
            idx[paper.key] = _sha256(dest)
            idx_file.write_text(json.dumps(idx, indent=2), encoding="utf-8")
            return dest
        except Exception as exc:
            last_err = exc
            if attempt <= retries:
                time.sleep(attempt * 2)
    raise RuntimeError(f"Failed to fetch {paper.filename}: {last_err}") from None
