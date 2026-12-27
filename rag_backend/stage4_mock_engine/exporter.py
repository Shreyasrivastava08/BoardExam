"""Export offline APK JSON packs with verified answer keys and scorecard stats."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from rag_backend import DEFAULT_MOBILE_MOCKS_DIR, DEFAULT_PROCESSED_DIR
from rag_backend.stage4_mock_engine.schemas import MockPaper


def verification_scorecard(mocks: List[MockPaper]) -> Dict[str, int]:
    counts: Counter[str] = Counter()
    for paper in mocks:
        for sec in paper.sections:
            all_qs = list(sec.questions)
            for slot in sec.or_slots:
                all_qs.extend([slot.primary, slot.alternative])
            for q in all_qs:
                if q.answer_key:
                    counts[q.answer_key.verification.status] += 1
    return {
        "verified": counts["verified"],
        "needs_review": counts["needs_review"],
        "not_applicable": counts["not_applicable"],
    }


def export_subject_mocks(
    subject_id: str,
    mocks: List[MockPaper],
    rankings: List[Dict[str, Any]] | None = None,
    mobile_mocks_dir: Path | None = None,
    processed_dir: Path | None = None,
) -> Path:
    mob_root = mobile_mocks_dir or DEFAULT_MOBILE_MOCKS_DIR
    mocks_dir = mob_root / subject_id / "mocks"
    mocks_dir.mkdir(parents=True, exist_ok=True)
    mock_files: List[str] = []
    for paper in mocks:
        fname = f"mock_{paper.paper_id}.json"
        (mocks_dir / fname).write_text(paper.model_dump_json(indent=2), encoding="utf-8")
        mock_files.append(f"{subject_id}/mocks/{fname}")

    if rankings is not None:
        payload = json.dumps({"subject": subject_id, "rankings": rankings}, indent=2, ensure_ascii=False)
        (mob_root / subject_id / "high_probability_2027.json").write_text(payload, encoding="utf-8")
        proc = (processed_dir or DEFAULT_PROCESSED_DIR) / subject_id
        proc.mkdir(parents=True, exist_ok=True)
        (proc / "high_probability_2027.json").write_text(payload, encoding="utf-8")

    manifest_path = mob_root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"subjects": {}}
    manifest.setdefault("subjects", {})[subject_id] = {
        "mocks": mock_files,
        "high_probability": f"{subject_id}/high_probability_2027.json",
        "verification_scorecard": verification_scorecard(mocks),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest_path
