"""Unit tests for tools.notebook_export CLI, size guard, and manifest builder."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from tools.notebook_export.cli import build_parser, generate_commands, main, select_targets
from tools.notebook_export.config import ARTIFACT_SPECS, SUBJECTS, resolve_notebook_id
from tools.notebook_export.manifest_builder import build_artifacts_manifest, update_audio_manifest
from tools.notebook_export.size_guard import BYTES_PER_MB, assign_delivery

REQUIRED_MANIFEST_FIELDS = {
    "id",
    "subject",
    "artifactType",
    "titleHi",
    "status",
    "delivery",
    "localPath",
    "sizeBytes",
    "ncertVerifyNote",
}

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_cli_arg_parsing_and_dry_run_all_subjects(capsys, monkeypatch) -> None:
    monkeypatch.setenv("NOTEBOOKLM_ID_PHYSICS", "nb-phy-123")
    parser = build_parser()
    args = parser.parse_args(
        ["--subject", "all", "--artifact", "all", "--dry-run", "--max-asset-mb", "35"]
    )
    assert args.subject == "all"
    assert args.artifact == "all"
    assert args.dry_run is True
    assert args.max_asset_mb == 35.0

    rc = main(["--subject", "all", "--artifact", "all", "--dry-run"])
    assert rc == 0
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert len(lines) == len(SUBJECTS) * len(ARTIFACT_SPECS)
    assert any("nb-phy-123" in ln for ln in lines)
    for subject in SUBJECTS.values():
        expected_id = resolve_notebook_id(subject)
        assert any(expected_id in ln for ln in lines)


def test_generate_commands_single_subject_and_artifact(tmp_path: Path) -> None:
    subjects, artifacts = select_targets("physics", "deck")
    cmds = generate_commands(subjects, artifacts, tmp_path)
    assert len(cmds) == 1
    assert "notebooklm-py generate slide-deck" in cmds[0]
    assert "physics_feb2027_review.pdf" in cmds[0]


def test_size_guard_switches_large_media_to_on_demand_cache() -> None:
    items = [
        {
            "id": "phy_mindmap",
            "artifactType": "mindmap",
            "localPath": "mindmaps/physics/physics_mindmap.json",
            "sizeBytes": 500_000,
        },
        {
            "id": "phy_table",
            "artifactType": "table",
            "localPath": "tables/physics/physics_pyq_table.csv",
            "sizeBytes": 200_000,
        },
        {
            "id": "phy_audio",
            "artifactType": "audio",
            "localPath": "audio/physics/physics_overview.mp3",
            "sizeBytes": 12 * BYTES_PER_MB,
        },
        {
            "id": "phy_deck",
            "artifactType": "deck",
            "localPath": "decks/physics/physics_feb2027_review.pdf",
            "sizeBytes": 35 * BYTES_PER_MB,
        },
    ]
    assigned, report = assign_delivery(items, max_asset_mb=40.0)
    by_id = {entry["id"]: entry for entry in assigned}

    assert by_id["phy_mindmap"]["delivery"] == "bundled"
    assert by_id["phy_table"]["delivery"] == "bundled"
    assert by_id["phy_audio"]["delivery"] == "bundled"
    assert by_id["phy_deck"]["delivery"] == "on_demand_cache"
    assert report.bundled_bytes <= report.budget_bytes
    assert report.on_demand_count == 1


def test_manifest_builder_fields_and_honest_status(tmp_path: Path) -> None:
    mindmap_file = tmp_path / "mindmaps" / "physics" / "physics_mindmap.json"
    mindmap_file.parent.mkdir(parents=True, exist_ok=True)
    mindmap_file.write_text('{"root": "electrostatics"}', encoding="utf-8")

    entries, report = build_artifacts_manifest(assets_root=tmp_path, max_asset_mb=40.0)
    assert len(entries) == len(SUBJECTS) * len(ARTIFACT_SPECS)

    for entry in entries:
        assert REQUIRED_MANIFEST_FIELDS.issubset(entry.keys())
        assert entry["status"] in {"ready", "pending_export"}
        assert entry["delivery"] in {"bundled", "on_demand_cache"}
        if entry["artifactType"] == "audio":
            assert entry["ncertVerifyNote"] is True

    by_id = {entry["id"]: entry for entry in entries}
    assert by_id["physics_mindmap"]["status"] == "ready"
    assert by_id["physics_mindmap"]["sizeBytes"] > 0
    assert by_id["physics_audio"]["status"] == "pending_export"
    assert by_id["physics_audio"]["delivery"] == "on_demand_cache"
    assert report.bundled_bytes <= report.budget_bytes


def test_update_audio_manifest_preserves_entries(tmp_path: Path) -> None:
    sample = [
        {
            "id": "phy_ch1_electrostatics",
            "subject": "physics",
            "chapter": "Electrostatics",
            "title": "Gauss Law & Electric Field Overview",
            "durationLabel": "08:45",
            "fileKey": "physics/electrostatics_overview.mp3",
        }
    ]
    manifest_path = tmp_path / "audio_manifest.json"
    manifest_path.write_text(json.dumps(sample), encoding="utf-8")

    updated = update_audio_manifest(manifest_path)
    assert len(updated) == 1
    assert updated[0]["fileKey"] == "physics/electrostatics_overview.mp3"
    assert updated[0]["ncertVerifyNote"] is True


def test_schema_fixtures_are_valid() -> None:
    mindmap = json.loads((FIXTURES_DIR / "sample_mindmap.json").read_text(encoding="utf-8"))
    assert mindmap["artifactType"] == "mindmap"
    assert "root" in mindmap and mindmap["root"]["children"]

    with (FIXTURES_DIR / "sample_pyq_table.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) >= 1
    assert {"year", "subject", "chapter", "topic_hi"}.issubset(rows[0].keys())
