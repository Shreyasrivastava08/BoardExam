"""Validate every offline pack item has correct_answer and solution_steps."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PACKS_DIR = Path("mobile/assets/study_packs")
SUBJECTS = ["151-Physics", "152-Chemistry", "153-Biology", "131-Math", "117-English", "101-Hindi"]


def main() -> int:
    errors = []
    print(f"{'Subject':<16} {'MCQs':>5} {'Cards':>6} {'Desc':>5} {'Missing'}")
    print("-" * 46)
    tot_m = tot_f = tot_d = 0
    for sid in SUBJECTS:
        path = PACKS_DIR / f"{sid}.json"
        if not path.exists():
            errors.append(f"Missing pack: {path}")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        mcqs = data.get("mcqs", [])
        cards = data.get("flashcards", [])
        desc = data.get("descriptive", [])
        missing = 0
        for bucket_name, items in (("mcq", mcqs), ("flashcard", cards), ("descriptive", desc)):
            for item in items:
                if not str(item.get("correct_answer", "")).strip():
                    errors.append(f"{sid} {bucket_name} {item.get('id')} missing correct_answer")
                    missing += 1
                steps = item.get("solution_steps")
                if not isinstance(steps, list) or not steps or not all(str(s).strip() for s in steps):
                    errors.append(f"{sid} {bucket_name} {item.get('id')} missing solution_steps")
                    missing += 1
        tot_m += len(mcqs)
        tot_f += len(cards)
        tot_d += len(desc)
        print(f"{sid:<16} {len(mcqs):>5} {len(cards):>6} {len(desc):>5} {missing:>7}")
        if len(mcqs) < 25 or len(cards) < 15 or len(desc) < 10:
            errors.append(f"{sid} below minimum counts (25/15/10)")
    print("-" * 46)
    print(f"{'TOTAL':<16} {tot_m:>5} {tot_f:>6} {tot_d:>5} {len(errors):>7}")
    if errors:
        print("\nVALIDATION ERRORS:")
        for e in errors[:20]:
            print(" -", e)
        return 1
    print("\nALL OFFLINE PACKS VALID: 0 items missing answers or solutions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
