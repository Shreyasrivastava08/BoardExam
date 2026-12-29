"""Unit tests for LaTeX OCR sanitizer, bilingual normalizer, and VLM fallback."""

from __future__ import annotations

from pathlib import Path

from content_pipeline.normalize import BilingualNormalizer, normalize_bilingual_query
from content_pipeline.ocr import FallbackOCRProvider, get_ocr_provider, sanitize_latex
from content_pipeline.vision import DiagramExtractor


def test_sanitize_latex_repairs_broken_delimiters_and_preserves_commands() -> None:
    raw = r"Find $ \frac{a}{b} + \sqrt{x ^ 2 + 1} \rightarrow \int \sum \alpha_i"
    cleaned = sanitize_latex(raw)
    assert cleaned.count("$") % 2 == 0
    for token in (r"\frac{a}{b}", r"\sqrt{x^2 + 1}", r"\rightarrow", r"\int", r"\sum", r"\alpha_i"):
        assert token in cleaned


def test_sanitize_latex_fixes_double_backslash_and_display_math() -> None:
    raw = r"Energy: $$ E = \\frac{1}{2} m v ^ 2"
    cleaned = sanitize_latex(raw)
    assert cleaned.startswith("Energy: $$")
    assert cleaned.endswith("$$")
    assert r"\frac{1}{2}" in cleaned
    assert "v^2" in cleaned


def test_sanitize_latex_balances_inline_braces() -> None:
    cleaned = sanitize_latex(r"Slope is $\frac{dy{dx}$")
    assert cleaned.count("{") == cleaned.count("}")


def test_ocr_provider_fallback_graceful(tmp_path: Path) -> None:
    sample = tmp_path / "eq.txt"
    sample.write_text(r"Force $F = m a \rightarrow \Delta p", encoding="utf-8")
    provider = get_ocr_provider("fallback")
    assert isinstance(provider, FallbackOCRProvider)
    result = provider.extract_text(sample)
    assert result.provider == "fallback"
    assert result.latex_sanitized is True
    assert result.text.count("$") % 2 == 0
    assert r"\Delta" in result.text


def test_bilingual_normalizer_hi_to_en_and_en_to_hi() -> None:
    hi_query = normalize_bilingual_query("अपवर्तन का नियम बताइए")
    assert "refraction" in hi_query.lower()

    en_query = normalize_bilingual_query("Explain refraction and catalyst")
    assert "अपवर्तन" in en_query
    assert "उत्प्रेरक" in en_query


def test_bilingual_normalizer_hinglish_alias() -> None:
    norm = BilingualNormalizer()
    out = norm.normalize("apavartan aur samakalan kya hai")
    assert "refraction" in out.lower()
    assert "अपवर्तन" in out
    assert "integration" in out.lower()
    assert "समाकलन" in out


def test_diagram_extractor_skips_gracefully_without_key(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("VLM_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    img = tmp_path / "circuit.png"
    img.write_bytes(b"fake")
    extractor = DiagramExtractor()
    res = extractor.extract(img, subject="151-Physics")
    assert set(["diagram_type", "labels", "equations_shown", "asset_path"]).issubset(res.keys())
    assert res["diagram_type"] == "unknown"
    assert res["labels"] == []
    assert res["equations_shown"] == []
    assert res["asset_path"] == str(img)
    assert res["skipped"] is True
