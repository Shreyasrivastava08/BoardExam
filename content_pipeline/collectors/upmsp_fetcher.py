"""Cloud PDF fetcher: discovers upmsp.edu.in links and downloads sources.yaml to /tmp."""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urljoin

import requests
import yaml

from content_pipeline import DEFAULT_SOURCES_PATH, DEFAULT_TMP_PDF_DIR
from content_pipeline.config.registry import SubjectRegistry, load_registry

logger = logging.getLogger(__name__)
HEADERS = {"User-Agent": "BoardExamCloudPipeline/1.0"}
PDF_HREF_RE = re.compile(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', re.IGNORECASE)


def _normalize_url(url: str) -> str:
    match = re.search(r"drive\.google\.com/file/d/([^/]+)", url)
    if match:
        return f"https://drive.google.com/uc?export=download&id={match.group(1)}"
    return url


def download_pdf(url: str, dest: Path, timeout: float = 20.0, retries: int = 2) -> bool:
    """Download a PDF with retry/timeout into ephemeral runner storage."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    target = _normalize_url(url)
    for attempt in range(1, retries + 2):
        try:
            resp = requests.get(target, headers=HEADERS, timeout=timeout, stream=True)
            resp.raise_for_status()
            first = next(resp.iter_content(chunk_size=1024), b"")
            if not first.startswith(b"%PDF"):
                logger.warning("Skipping non-PDF response: %s", url)
                return False
            with dest.open("wb") as fh:
                fh.write(first)
                for chunk in resp.iter_content(chunk_size=65536):
                    if chunk:
                        fh.write(chunk)
            return True
        except (requests.RequestException, OSError) as exc:
            logger.warning("Download attempt %d failed for %s: %s", attempt, url, exc)
            if attempt <= retries:
                time.sleep(attempt)
    return False


def discover_upmsp_links(page_url: str, subject_code: str, timeout: float = 10.0) -> List[str]:
    """Best-effort discovery of subject PDF links from an official upmsp.edu.in HTML page."""
    try:
        resp = requests.get(page_url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        links = [urljoin(page_url, href) for href in PDF_HREF_RE.findall(resp.text)]
        return [u for u in dict.fromkeys(links) if subject_code in u]
    except requests.RequestException as exc:
        logger.warning("Auto-discover skipped for %s: %s", page_url, exc)
        return []


def fetch_all_sources(
    tmp_dir: Path | None = None,
    sources_path: Path | None = None,
    subject_id: str | None = None,
    registry: SubjectRegistry | None = None,
    auto_discover: bool = True,
) -> Dict[str, List[str]]:
    reg = registry or load_registry()
    root = tmp_dir or DEFAULT_TMP_PDF_DIR
    src_file = sources_path or DEFAULT_SOURCES_PATH
    cfg: Dict[str, Any] = yaml.safe_load(src_file.read_text(encoding="utf-8")) if src_file.exists() else {}
    summary: Dict[str, List[str]] = {"downloaded": [], "failed": []}
    for subj in reg.filter_subjects(subject_id):
        for entry in (cfg.get("subjects") or {}).get(subj.id) or []:
            cat = entry.get("category", "pyqs")
            name = entry.get("filename") or f"{entry.get('year', '0000')}_set{subj.set_prefix}{entry.get('set', 'all')}_{cat}.pdf"
            dest = root / subj.id / cat / name
            ok = download_pdf(str(entry["url"]), dest)
            summary["downloaded" if ok else "failed"].append(str(dest) if ok else str(entry["url"]))
        disc = cfg.get("auto_discover") or {}
        if auto_discover and disc.get("enabled"):
            for cat, key in (("syllabus", "syllabus_page"), ("model_papers", "model_paper_page")):
                page = disc.get(key)
                if not page:
                    continue
                for idx, url in enumerate(discover_upmsp_links(page, subj.code), start=1):
                    dest = root / subj.id / cat / f"upmsp_{subj.code}_{cat}_{idx}.pdf"
                    ok = download_pdf(url, dest)
                    summary["downloaded" if ok else "failed"].append(str(dest) if ok else url)
    return summary
