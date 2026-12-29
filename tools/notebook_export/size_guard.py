"""APK asset size budget checker for bundled vs on-demand delivery."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_MAX_ASSET_MB = 40.0
BYTES_PER_MB = 1024 * 1024
LIGHTWEIGHT_TYPES = frozenset({"mindmap", "table"})
LIGHTWEIGHT_SUFFIXES = frozenset({".json", ".csv"})


@dataclass(frozen=True)
class BudgetReport:
    """Summary of asset budget allocation."""

    max_asset_mb: float
    budget_bytes: int
    bundled_bytes: int
    on_demand_bytes: int
    bundled_count: int
    on_demand_count: int


def is_lightweight(artifact_type: str, local_path: str) -> bool:
    """Return True for lightweight JSON/CSV artifacts suited for bundling."""
    if artifact_type in LIGHTWEIGHT_TYPES:
        return True
    return Path(local_path).suffix.lower() in LIGHTWEIGHT_SUFFIXES


def measure_directory_bytes(directory: Path) -> int:
    """Return total byte size of all regular files under a directory."""
    if not directory.exists():
        return 0
    return sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())


def assign_delivery(
    items: list[dict[str, Any]],
    max_asset_mb: float = DEFAULT_MAX_ASSET_MB,
) -> tuple[list[dict[str, Any]], BudgetReport]:
    """Assign bundled vs on_demand_cache delivery within the APK size budget.

    Lightweight JSON/CSV entries are prioritized for bundling. Large media
    (MP3, PDF, PNG) or any item exceeding remaining budget switches to
    ``on_demand_cache``.
    """
    if max_asset_mb < 0:
        raise ValueError("max_asset_mb must be non-negative")

    budget_bytes = int(max_asset_mb * BYTES_PER_MB)
    bundled_bytes = 0
    on_demand_bytes = 0
    bundled_count = 0
    on_demand_count = 0

    result = [dict(item) for item in items]
    # Prioritize lightweight artifacts so core offline schemas stay bundled.
    ordered_indices = sorted(
        range(len(result)),
        key=lambda idx: (
            0 if is_lightweight(result[idx].get("artifactType", ""), result[idx].get("localPath", "")) else 1,
            result[idx].get("sizeBytes", 0),
        ),
    )

    for idx in ordered_indices:
        item = result[idx]
        size_bytes = max(0, int(item.get("sizeBytes", 0)))
        light = is_lightweight(item.get("artifactType", ""), item.get("localPath", ""))

        if size_bytes == 0:
            delivery = "bundled" if light else "on_demand_cache"
        elif bundled_bytes + size_bytes <= budget_bytes:
            delivery = "bundled"
        else:
            delivery = "on_demand_cache"

        item["delivery"] = delivery
        if delivery == "bundled":
            bundled_bytes += size_bytes
            bundled_count += 1
        else:
            on_demand_bytes += size_bytes
            on_demand_count += 1

    report = BudgetReport(
        max_asset_mb=max_asset_mb,
        budget_bytes=budget_bytes,
        bundled_bytes=bundled_bytes,
        on_demand_bytes=on_demand_bytes,
        bundled_count=bundled_count,
        on_demand_count=on_demand_count,
    )
    return result, report
