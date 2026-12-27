"""Optional Gemini Notebook (NotebookLM) auto-sync via notebooklm-py."""

from __future__ import annotations

import asyncio
import inspect
from pathlib import Path

MAX_FREE_SOURCES = 50


async def _sync_async(subject: str, files: list[Path]) -> int:
    from notebooklm import NotebookLMClient

    client_ctx = NotebookLMClient.from_storage()
    if inspect.isawaitable(client_ctx):
        client_ctx = await client_ctx

    uploaded = 0
    async with client_ctx as client:
        nb = await client.notebooks.create(f"UP Board Class 12 - {subject.title()}")
        print(f"[SYNC] Created NotebookLM notebook: {nb.id}")
        for pdf_path in files[:MAX_FREE_SOURCES]:
            await client.sources.add_file(nb.id, str(pdf_path))
            uploaded += 1
            print(f"  + Uploaded ({uploaded}/{min(len(files), MAX_FREE_SOURCES)}): {pdf_path.name}")
    return uploaded


def sync_subject_notebook(subject: str, pdf_paths: list[Path]) -> int:
    """Bulk-upload verified PDFs into one NotebookLM notebook (max 50 sources)."""
    unique_files = list(dict.fromkeys(p for p in pdf_paths if p.exists()))
    if not unique_files:
        print("[SYNC] No PDFs available to upload.")
        return 0
    if len(unique_files) > MAX_FREE_SOURCES:
        print(f"[SYNC] Capping upload at {MAX_FREE_SOURCES} sources (free tier limit).")

    try:
        return asyncio.run(_sync_async(subject, unique_files))
    except ImportError:
        print("[SYNC] notebooklm-py is not installed. Run `pip install notebooklm-py`.")
        return 0
    except FileNotFoundError:
        print(
            "[SYNC] NotebookLM auth storage not found. "
            "Run `notebooklm login` once in your terminal, then retry --sync-notebook."
        )
        return 0
    except Exception as exc:
        print(f"[SYNC] NotebookLM sync skipped ({exc}). Run `notebooklm login` if auth expired.")
        return 0
