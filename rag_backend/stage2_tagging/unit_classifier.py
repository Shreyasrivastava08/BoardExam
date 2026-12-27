"""Syllabus unit classifier with fine-tuned BERT checkpoint or keyword fallback."""

from __future__ import annotations

from typing import Dict, List, Tuple


class UnitClassifier:
    """Maps a question text to the closest UPMSP syllabus unit with confidence."""

    def __init__(self, unit_titles: List[str], checkpoint_path: str | None = None) -> None:
        self.unit_titles = unit_titles or ["General"]
        self.checkpoint_path = checkpoint_path
        self._pipe = None

    def _try_load_checkpoint(self) -> bool:
        if not self.checkpoint_path or self._pipe is not None:
            return self._pipe is not None
        try:
            from transformers import pipeline

            self._pipe = pipeline("text-classification", model=self.checkpoint_path)
            return True
        except Exception:
            return False

    def classify(self, text: str) -> Tuple[str, float]:
        if self._try_load_checkpoint() and self._pipe is not None:
            out = self._pipe(text[:512])[0]
            return str(out["label"]), round(float(out["score"]), 3)
        tokens = set(text.lower().split())
        best_unit = self.unit_titles[0]
        best_score = 0.0
        for title in self.unit_titles:
            words = {w.strip("(),.-") for w in title.lower().split() if len(w) > 2}
            if not words:
                continue
            overlap = len(tokens & words) / len(words)
            if overlap > best_score:
                best_score = overlap
                best_unit = title
        confidence = round(max(0.35, min(0.95, 0.35 + best_score)), 3)
        return best_unit, confidence


def tag_units(questions: List[Dict], unit_titles: List[str], checkpoint_path: str | None = None) -> List[Dict]:
    clf = UnitClassifier(unit_titles, checkpoint_path=checkpoint_path)
    tagged: List[Dict] = []
    for q in questions:
        unit, conf = clf.classify(q.get("text", ""))
        tagged.append({**q, "unit": unit, "unit_confidence": conf})
    return tagged
