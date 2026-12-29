"""CLI for batch NotebookLM artifact export planning and manifest generation."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .config import ARTIFACT_SPECS, SUBJECTS, ArtifactSpec, SubjectConfig, resolve_notebook_id
from .manifest_builder import (
    build_artifacts_manifest,
    expected_relative_path,
    update_audio_manifest,
    write_json,
)
from .size_guard import DEFAULT_MAX_ASSET_MB


def build_parser() -> argparse.ArgumentParser:
    """Create argument parser for the NotebookLM batch exporter CLI."""
    parser = argparse.ArgumentParser(
        prog="notebook-export",
        description="Plan NotebookLM artifact exports and build offline asset manifests.",
    )
    parser.add_argument(
        "--subject",
        choices=[*SUBJECTS.keys(), "all"],
        default="all",
        help="Target UPMSP Class 12 subject code or 'all'.",
    )
    parser.add_argument(
        "--artifact",
        choices=[*ARTIFACT_SPECS.keys(), "all"],
        default="all",
        help="Artifact type to export or 'all'.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print exact notebooklm-py commands without executing external auth calls.",
    )
    parser.add_argument(
        "--max-asset-mb",
        type=float,
        default=DEFAULT_MAX_ASSET_MB,
        help=f"APK bundled asset budget in MB (default: {DEFAULT_MAX_ASSET_MB}).",
    )
    parser.add_argument(
        "--assets-dir",
        type=Path,
        default=Path("mobile/assets"),
        help="Path to mobile/assets directory.",
    )
    parser.add_argument(
        "--write-manifests",
        action="store_true",
        help="Write artifacts_manifest.json and update audio_manifest.json.",
    )
    return parser


def select_targets(
    subject_arg: str, artifact_arg: str
) -> tuple[list[SubjectConfig], list[ArtifactSpec]]:
    """Resolve CLI subject and artifact selectors into ordered config lists."""
    subjects = list(SUBJECTS.values()) if subject_arg == "all" else [SUBJECTS[subject_arg]]
    artifacts = (
        list(ARTIFACT_SPECS.values()) if artifact_arg == "all" else [ARTIFACT_SPECS[artifact_arg]]
    )
    return subjects, artifacts


def generate_commands(
    subjects: list[SubjectConfig],
    artifacts: list[ArtifactSpec],
    assets_dir: Path,
) -> list[str]:
    """Build exact notebooklm-py commands for dry-run inspection."""
    commands: list[str] = []
    for subject in subjects:
        notebook_id = resolve_notebook_id(subject)
        for spec in artifacts:
            rel_path = expected_relative_path(subject, spec)
            out_path = (assets_dir / rel_path).as_posix()
            cmd = (
                f"notebooklm-py generate {spec.cli_subcommand} "
                f"--notebook-id {notebook_id} --language hi --output {out_path}"
            )
            commands.append(cmd)
    return commands


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for CLI execution."""
    args = build_parser().parse_args(argv)
    subjects, artifacts = select_targets(args.subject, args.artifact)
    commands = generate_commands(subjects, artifacts, args.assets_dir)

    if args.dry_run or not args.write_manifests:
        for cmd in commands:
            print(cmd)

    if args.write_manifests:
        entries, report = build_artifacts_manifest(
            assets_root=args.assets_dir,
            subjects=subjects,
            artifacts=artifacts,
            max_asset_mb=args.max_asset_mb,
        )
        write_json(args.assets_dir / "artifacts_manifest.json", entries)
        audio_manifest = args.assets_dir / "audio" / "audio_manifest.json"
        if audio_manifest.is_file():
            write_json(audio_manifest, update_audio_manifest(audio_manifest))
        print(
            f"Wrote {len(entries)} manifest entries "
            f"(bundled={report.bundled_count}, on_demand_cache={report.on_demand_count}, "
            f"budget={report.max_asset_mb:.1f} MB)."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
