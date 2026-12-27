"""CSV and JSON exporter for ranked 2027 probability clusters."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from backend.db.models import QuestionCluster

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"

CSV_FIELDS = (
    "id",
    "subject",
    "chapter",
    "marks",
    "question_type",
    "bloom_level",
    "difficulty",
    "repeat_count",
    "years_asked",
    "set_codes",
    "probability_score",
    "probability_tier",
    "is_synthetic",
    "representative_en",
    "representative_hi",
)


def _to_row(cluster: QuestionCluster) -> dict:
    return {field: getattr(cluster, field) for field in CSV_FIELDS}


def export_clusters(
    clusters: Iterable[QuestionCluster],
    subject: str = "physics",
    output_dir: Path = OUTPUT_DIR,
) -> tuple[Path, Path]:
    """Write ranked clusters to CSV and JSON files in data/output/."""
    output_dir.mkdir(parents=True, exist_ok=True)
    ranked = sorted(
        clusters,
        key=lambda c: (c.probability_score, c.repeat_count),
        reverse=True,
    )
    rows = [_to_row(c) for c in ranked]

    slug = subject.strip().lower()
    csv_path = output_dir / f"{slug}_2027_probability.csv"
    json_path = output_dir / f"{slug}_2027_probability.json"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    json_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    return csv_path, json_path
