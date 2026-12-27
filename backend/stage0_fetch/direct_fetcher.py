"""Tier 1 (UPMSP) & Direct Tier 2 fetcher using httpx + BeautifulSoup."""

from __future__ import annotations

import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from backend.stage0_fetch.manifest import FetchManifest, verify_pdf_readable

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; BoardExamResearch/1.0)"}


def _infer_filename(url: str, subject_code: str, fallback_idx: int) -> str:
    stem = Path(urlparse(url).path).stem
    year_match = re.search(r"(20\d{2})", stem)
    year = year_match.group(1) if year_match else "2025"
    code_match = re.search(r"(3\d{2}[A-Za-z]{2})", stem)
    set_code = code_match.group(1).upper() if code_match else f"SET{fallback_idx:02d}"
    return f"{subject_code}_{year}_{set_code}.pdf"


def _extract_pdf_links(html: str, base_url: str, keyword: str = "") -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        href = urljoin(base_url, anchor["href"].strip())
        if ".pdf" not in href.lower():
            continue
        label = (anchor.get_text(" ", strip=True) + " " + href).lower()
        if keyword and keyword.lower() not in label:
            continue
        if href not in links:
            links.append(href)
    return links


def _save_pdf_bytes(
    url: str, content: bytes, dest_path: Path, manifest: FetchManifest, source: str, subject: str
) -> Path | None:
    if not content.startswith(b"%PDF"):
        return None
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_bytes(content)
    ok, note = verify_pdf_readable(dest_path)
    manifest.record(url, dest_path, source, subject, ok, note)
    if not ok:
        print(f"[WARN] {dest_path.name} failed check: {note}")
        return None
    print(f"[OK] Saved & verified: {dest_path.name}")
    return dest_path


def download_pdf(
    client: httpx.Client, url: str, dest_path: Path, manifest: FetchManifest, source: str, subject: str
) -> Path | None:
    """Download one PDF, verify it with PyMuPDF, and update the manifest."""
    if manifest.has_url(url):
        print(f"[SKIP] Already downloaded: {dest_path.name}")
        return Path(manifest.entries[url]["local_path"])
    try:
        resp = client.get(url, follow_redirects=True)
        resp.raise_for_status()
        return _save_pdf_bytes(url, resp.content, dest_path, manifest, source, subject)
    except Exception as exc:
        print(f"[FAIL] {url} -> {exc}")
        return None


def fetch_direct_portal(
    page_url: str, dest_dir: Path, subject: str, subject_code: str, manifest: FetchManifest,
    source_name: str, delay: float = 1.5, max_files: int = 10, keyword: str = "",
) -> list[Path]:
    """Download a direct .pdf URL or scrape a portal page for PDF links."""
    saved: list[Path] = []
    try:
        with httpx.Client(headers=HEADERS, timeout=25.0) as client:
            if urlparse(page_url).path.lower().endswith(".pdf"):
                fname = Path(urlparse(page_url).path).name or _infer_filename(page_url, subject_code, 1)
                path = download_pdf(client, page_url, dest_dir / fname, manifest, source_name, subject)
                return [path] if path else []
            resp = client.get(page_url, follow_redirects=True)
            resp.raise_for_status()
            if resp.content.startswith(b"%PDF"):
                path = _save_pdf_bytes(page_url, resp.content, dest_dir / _infer_filename(page_url, subject_code, 1), manifest, source_name, subject)
                return [path] if path else []
            for idx, pdf_url in enumerate(_extract_pdf_links(resp.text, page_url, keyword=keyword)[:max_files], start=1):
                path = download_pdf(client, pdf_url, dest_dir / _infer_filename(pdf_url, subject_code, idx), manifest, source_name, subject)
                if path:
                    saved.append(path)
                time.sleep(delay)
    except Exception as exc:
        print(f"[WARN] {source_name} unreachable ({page_url}): {exc}")
    return saved
