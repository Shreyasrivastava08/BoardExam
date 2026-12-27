"""Hydrate notebooklm-py auth state safely from NOTEBOOKLM_AUTH_JSON env var."""

from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

ENV_VAR = "NOTEBOOKLM_AUTH_JSON"


@contextmanager
def hydrated_auth_file(env_var: str = ENV_VAR) -> Iterator[Path]:
    """Write NOTEBOOKLM_AUTH_JSON to a private temp file and remove it on exit."""
    raw = os.environ.get(env_var, "").strip()
    if not raw:
        raise RuntimeError(
            f"Missing required GitHub Secret environment variable: {env_var}"
        )
    try:
        json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{env_var} is not valid JSON: {exc.msg}") from None

    fd, tmp_name = tempfile.mkstemp(prefix="nlm_auth_", suffix=".json")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(raw)
        try:
            os.chmod(tmp_path, 0o600)
        except OSError:
            pass
        yield tmp_path
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


async def open_client_from_env():
    """Return an authenticated NotebookLMClient hydrated from NOTEBOOKLM_AUTH_JSON."""
    from notebooklm import NotebookLMClient

    with hydrated_auth_file() as auth_path:
        return await NotebookLMClient.from_storage(str(auth_path))
