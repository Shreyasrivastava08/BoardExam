"""Offline unit tests for tools/mock_factory (10 unique 70-mark mocks per subject)."""

from __future__ import annotations

import json
from pathlib import Path

from tools.mock_factory.batch_assembler import assemble_subject_mocks
from tools.mock_factory.config import load_subject_blueprints
from tools.mock_factory.exporters import export_all_mocks
from tools.mock_factory.validator import compute_overlap_pct, validate_all


def _sample_corpus(subject_id: str) -> list[dict]:
    items = []
    for i in range(40):
        items.append({
            "id": f"q-{subject_id}-{i}",
            "subject": subject_id,
            "unit": f"अध्याय {i % 5 + 1}",
            "question_type": "mcq" if i < 20 else "short_2",
            "marks": 1 if i < 20 else 3,
            "difficulty": "Medium",
            "question_text": f"भौतिक विज्ञान का अभ्यास प्रश्न संख्या {i} हल कीजिए।",
            "options": ["अ", "ब", "स", "द"] if i < 20 else [],
            "correct_answer": "विकल्प अ: सही मान" if i < 20 else f"अंतिम उत्तर {i}",
            "solution_steps": [
                f"दिए गए सूत्र में मान रखने पर गणना प्राप्त होती है ({i})।",
                f"समीकरण सरल करने पर अंतिम परिणाम निकलता है ({i})।",
            ],
            "quick_tip": "मुख्य सूत्र हमेशा याद रखें।",
            "source_type": "practice",
            "verified": True,
        })
    return items


def test_assembles_10_unique_70_mark_mocks_zero_missing(tmp_path: Path) -> None:
    bps = load_subject_blueprints()
    phy_mocks = assemble_subject_mocks("151-Physics", bps["151-Physics"], _sample_corpus("151-Physics"), mocks_per_subject=10)
    math_mocks = assemble_subject_mocks("131-Math", bps["131-Math"], _sample_corpus("131-Math"), mocks_per_subject=10)

    assert len(phy_mocks) == 10
    assert len(math_mocks) == 10
    assert all(m["total_marks"] == 70 for m in phy_mocks)
    assert all(m["total_marks"] == 70 for m in math_mocks)
    assert phy_mocks[0]["blueprint_mode"] == "official_70"
    assert math_mocks[0]["blueprint_mode"] == "scaled_70_practice"
    assert compute_overlap_pct(phy_mocks) < 100.0

    cat = export_all_mocks(
        {"151-Physics": phy_mocks, "131-Math": math_mocks},
        mock_banks_dir=tmp_path / "mb",
        booklets_dir=tmp_path / "bk",
    )
    catalog = json.loads(cat.read_text(encoding="utf-8"))
    assert catalog["total_mocks"] == 20
    assert (tmp_path / "bk" / "INDEX.md").exists()

    ok, rows, errors = validate_all(
        mock_banks_dir=tmp_path / "mb", study_packs_dir=tmp_path / "sp", expected_mocks=None
    )
    assert ok, errors
    assert all(r["missing"] == 0 for r in rows)
