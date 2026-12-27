"""Tests for JSON/CSV normalization and mobile study pack bundling."""

from __future__ import annotations

import json
from pathlib import Path

from content_pipeline.bundlers.pack_bundler import bundle_mobile_packs
from content_pipeline.config.registry import load_registry


def test_bundles_normalized_subject_pack_and_manifest(tmp_path: Path) -> None:
    exports = tmp_path / "exports"
    mobile_packs = tmp_path / "study_packs"
    art_dir = exports / "151-Physics" / "artifacts"
    art_dir.mkdir(parents=True)

    (art_dir / "quiz.json").write_text(
        json.dumps({
            "questions": [{
                "unit": "Electrostatics",
                "question": "SI unit of electric flux?",
                "answerOptions": [
                    {"text": "N m2 / C", "isCorrect": True},
                    {"text": "J / C", "isCorrect": False},
                ],
                "hint": "Phi = E * A",
            }]
        }),
        encoding="utf-8",
    )
    (art_dir / "flashcards.json").write_text(
        json.dumps({"cards": [{"unit": "Optics", "front": "Snell's Law", "back": "n1 sin i = n2 sin r"}]}),
        encoding="utf-8",
    )
    (art_dir / "mindmap.json").write_text(
        json.dumps({"title": "Physics Map", "root": {"label": "Physics", "children": [{"label": "Optics"}]}}),
        encoding="utf-8",
    )
    (art_dir / "data.csv").write_text(
        "topic,unit,frequency,years,sets,notes\nGauss Law,Electrostatics,4,2022;2023;2024;2025,GA;GB,High yield\n",
        encoding="utf-8",
    )

    manifest = bundle_mobile_packs(
        exports_dir=exports,
        mobile_packs_dir=mobile_packs,
        subject_id="151-Physics",
        registry=load_registry(),
    )

    assert len(manifest["subjects"]) == 1
    entry = manifest["subjects"][0]
    assert entry["id"] == "151-Physics"
    assert entry["counts"] == {"mcqs": 1, "flashcards": 1, "topic_frequency": 1}

    pack_dir = mobile_packs / "151-Physics"
    mcqs = json.loads((pack_dir / "mcqs.json").read_text(encoding="utf-8"))
    assert mcqs["items"][0]["answer_index"] == 0
    assert mcqs["items"][0]["options"] == ["N m2 / C", "J / C"]

    freq = json.loads((pack_dir / "topic_frequency.json").read_text(encoding="utf-8"))
    assert freq["rows"][0]["years"] == ["2022", "2023", "2024", "2025"]
    assert (mobile_packs / "manifest.json").exists()
