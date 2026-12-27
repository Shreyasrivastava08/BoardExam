"""Tests for Stage 1 noise filter/segmenter and Stage 2 Bloom's classifier."""

from __future__ import annotations

from rag_backend.stage1_ingestion.noise_filter import clean_exam_text
from rag_backend.stage1_ingestion.question_segmenter import QuestionSegmenter
from rag_backend.stage2_tagging.bloom_classifier import BLOOM_LEVELS, BiLSTMBloomClassifier, classify_bloom


def test_noise_filter_strips_upmsp_junk_keeps_bilingual() -> None:
    raw = (
        "Roll No. 1234567\n"
        "अनुक्रमांक 1234567\n"
        "346 (GA)\n"
        "P.T.O.\n"
        "1. State Gauss's Law in electrostatics.\n"
        "विद्युत स्थैतिकी में गॉस का नियम लिखिए।\n"
        "Page 2 of 8\n"
        "12\n"
    )
    cleaned = clean_exam_text(raw)
    assert "Roll No." not in cleaned
    assert "अनुक्रमांक" not in cleaned
    assert "346 (GA)" not in cleaned
    assert "P.T.O." not in cleaned
    assert "Page 2 of 8" not in cleaned
    assert "Gauss's Law" in cleaned
    assert "गॉस का नियम" in cleaned


def test_segmenter_handles_or_blocks_and_subparts() -> None:
    text = (
        "1. Derive lens maker formula. [5]\n"
        "(a) State assumptions\n"
        "OR\n"
        "Explain Huygens principle with diagram.\n"
    )
    qs = QuestionSegmenter().segment(text, year="2025", set_code="GA")
    assert len(qs) == 1
    assert qs[0]["has_or"] is True
    assert qs[0]["marks"] == 5
    assert len(qs[0]["sub_parts"]) == 1
    assert "Huygens" in qs[0]["alt_text"]


def test_bloom_hybrid_rules_and_bilstm() -> None:
    lvl, conf = classify_bloom("Derive the expression for magnetic field.")
    assert lvl == "Analyze"
    assert conf > 0.5
    model = BiLSTMBloomClassifier()
    fallback_lvl, fallback_conf = classify_bloom("xyzqwerty unknown token", model=model)
    assert fallback_lvl in BLOOM_LEVELS
    assert 0.0 <= fallback_conf <= 1.0
