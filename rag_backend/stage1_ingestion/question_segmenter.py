"""BERT-ready question boundary segmenter with deterministic UPMSP post-processing."""

from __future__ import annotations

import re
from typing import Any, Dict, List

Q_START_RE = re.compile(r"^(?:Q\.?\s*)?(\d{1,2})\s*[\.\)]\s+(.+)$")
SUBPART_RE = re.compile(r"^(?:\([a-zivx]+\)|\([क-ह]\)|[a-z]\))\s+(.+)$", re.IGNORECASE)
OR_RE = re.compile(r"^\s*(?:OR|अथवा)\s*$", re.IGNORECASE)
MARKS_RE = re.compile(r"[\[\(](\d{1,2})\s*(?:marks?|अंक)?[\]\)]", re.IGNORECASE)


class QuestionSegmenter:
    """Segments cleaned exam text into numbered questions, sub-parts, and OR blocks."""

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name
        self._tokenizer = None
        self._model = None

    def _load_bert_if_configured(self) -> bool:
        if not self.model_name or self._model is not None:
            return self._model is not None
        try:
            from transformers import AutoModelForTokenClassification, AutoTokenizer

            self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self._model = AutoModelForTokenClassification.from_pretrained(self.model_name)
            return True
        except Exception:
            return False

    def segment(self, cleaned_text: str, year: str = "", set_code: str = "") -> List[Dict[str, Any]]:
        """Split text into structured question blocks preserving sub-parts and OR pairs."""
        self._load_bert_if_configured()
        blocks: List[Dict[str, Any]] = []
        current: Dict[str, Any] | None = None
        in_or = False
        for line in cleaned_text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if OR_RE.match(stripped) and current is not None:
                in_or = True
                current["has_or"] = True
                continue
            q_match = Q_START_RE.match(stripped)
            if q_match:
                if current:
                    blocks.append(self._finalize(current))
                num, rest = int(q_match.group(1)), q_match.group(2)
                in_or = False
                current = {
                    "number": num, "text": rest, "alt_text": "",
                    "sub_parts": [], "has_or": False, "year": year, "set_code": set_code,
                }
                continue
            if current is None:
                continue
            if SUBPART_RE.match(stripped) and not in_or:
                current["sub_parts"].append(stripped)
            if in_or:
                current["alt_text"] = f"{current['alt_text']} {stripped}".strip()
            else:
                current["text"] = f"{current['text']} {stripped}".strip()
        if current:
            blocks.append(self._finalize(current))
        return blocks

    @staticmethod
    def _finalize(block: Dict[str, Any]) -> Dict[str, Any]:
        m = MARKS_RE.search(block["text"])
        marks = int(m.group(1)) if m else 1
        return {**block, "marks": marks}
