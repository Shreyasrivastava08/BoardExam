"""Dynamic Tier 2 fetcher using headless Playwright to intercept PDF responses."""

from __future__ import annotations

from pathlib import Path

from backend.stage0_fetch.manifest import FetchManifest, verify_pdf_readable


def fetch_with_browser(
    page_url: str,
    dest_dir: Path,
    subject: str,
    subject_code: str,
    manifest: FetchManifest,
    selectors: list[str],
    source_name: str = "SelfStudys",
    timeout_ms: int = 20000,
) -> list[Path]:
    """Open a JS-rendered portal, click download triggers, and save PDF responses."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[SKIP] playwright not installed; run `playwright install chromium`.")
        return []

    saved: list[Path] = []
    captured: list[tuple[str, bytes]] = []

    def handle_response(response) -> None:
        ctype = response.headers.get("content-type", "").lower()
        if "application/pdf" not in ctype:
            return
        try:
            body = response.body()
            if body.startswith(b"%PDF"):
                captured.append((response.url, body))
        except Exception:
            pass

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            page.on("response", handle_response)
            page.goto(page_url, timeout=timeout_ms, wait_until="domcontentloaded")
            page.wait_for_timeout(1500)
            for selector in selectors:
                loc = page.locator(selector).first
                if loc.count() > 0:
                    loc.click(timeout=5000)
                    page.wait_for_timeout(2500)
                    if captured:
                        break
            browser.close()
    except Exception as exc:
        print(f"[WARN] Playwright failed for {source_name} ({page_url}): {exc}")
        return saved

    dest_dir.mkdir(parents=True, exist_ok=True)
    for idx, (pdf_url, content) in enumerate(captured, start=1):
        if manifest.has_url(pdf_url):
            saved.append(Path(manifest.entries[pdf_url]["local_path"]))
            continue
        dest_path = dest_dir / f"{subject_code}_2025_WEB{idx:02d}.pdf"
        dest_path.write_bytes(content)
        ok, note = verify_pdf_readable(dest_path)
        manifest.record(pdf_url, dest_path, source_name, subject, ok, note)
        if ok:
            print(f"[OK] Intercepted & verified: {dest_path.name}")
            saved.append(dest_path)
    return saved
