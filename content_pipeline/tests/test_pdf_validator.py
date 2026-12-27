"""Tests for copy-protected, oversized, zero-text, and >50-source detection."""

from __future__ import annotations

from pathlib import Path

from content_pipeline.config.registry import load_registry
from content_pipeline.validators.pdf_validator import inspect_pdf, validate_workspace


def test_detects_encrypted_pdf(make_encrypted_pdf) -> None:
    pdf = make_encrypted_pdf("locked.pdf")
    result = inspect_pdf(pdf, category="pyqs")
    assert result["ok"] is False
    assert result["encrypted"] is True
    assert "encrypted_or_copy_protected" in result["issues"]


def test_detects_zero_text_pdf(make_blank_pdf) -> None:
    pdf = make_blank_pdf("scan.pdf")
    result = inspect_pdf(pdf, category="pyqs")
    assert result["ok"] is False
    assert result["zero_text"] is True
    assert "zero_text_needs_ocr" in result["issues"]


def test_detects_oversized_pdf(make_valid_pdf) -> None:
    pdf = make_valid_pdf("huge.pdf")
    result = inspect_pdf(pdf, category="pyqs", max_file_mb=200.0, size_bytes_override=205 * 1024 * 1024)
    assert result["ok"] is False
    assert any("exceeds_max_size_mb" in i for i in result["issues"])


def test_valid_pdf_and_workspace_source_limit(tmp_path: Path, make_valid_pdf) -> None:
    raw = tmp_path / "raw"
    state = tmp_path / "state"
    pyqs_dir = raw / "151-Physics" / "pyqs"
    for i in range(51):
        make_valid_pdf(f"paper_{i:02d}.pdf", text=f"Physics question {i}", folder=pyqs_dir)
    reg = load_registry()
    report = validate_workspace(raw_dir=raw, state_dir=state, subject_id="151-Physics", registry=reg)
    info = report["subjects"]["151-Physics"]
    assert info["count"] == 51
    assert info["valid_count"] == 51
    assert info["exceeds_source_limit"] is True
    assert (state / "validation_report.json").exists()
