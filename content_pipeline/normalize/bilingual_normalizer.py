"""Glossary-driven Hindi-English/Hinglish normalizer for vector recall."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_GLOSSARY_PATH = (
    Path(__file__).resolve().parents[1] / "config" / "bilingual_glossary.json"
)

# Common Romanized (Hinglish) spellings mapped to canonical English terms.
HINGLISH_ALIASES: Dict[str, str] = {
    "apavartan": "refraction",
    "apvartan": "refraction",
    "paravartan": "reflection",
    "vivartan": "diffraction",
    "vyatikaran": "interference",
    "dhruvan": "polarization",
    "pratirodhakta": "resistivity",
    "dharita": "capacitance",
    "preran": "induction",
    "ardhchalak": "semiconductor",
    "sanyojakta": "valency",
    "utprerak": "catalyst",
    "oxikaran": "oxidation",
    "apchayan": "reduction",
    "aanuvanshiki": "genetics",
    "utparivartan": "mutation",
    "nishachen": "fertilization",
    "nishechan": "fertilization",
    "pratiraksha": "immunity",
    "paritantra": "ecosystem",
    "samakalan": "integration",
    "avakalan": "differentiation",
    "avkalan": "differentiation",
    "aavyuh": "matrix",
    "sarnik": "determinant",
    "sadish": "vector",
    "prayikta": "probability",
}


class BilingualNormalizer:
    """Expands Hindi, Hinglish, and English terms into canonical bilingual pairs."""

    def __init__(self, glossary_path: Optional[Path] = None) -> None:
        self.glossary_path = Path(glossary_path or DEFAULT_GLOSSARY_PATH)
        self.terms: List[Tuple[str, str, str]] = []
        self._en_to_hi: Dict[str, str] = {}
        self._hi_to_en: Dict[str, str] = {}
        self._load()

    def _load(self) -> None:
        if not self.glossary_path.exists():
            return
        data = json.loads(self.glossary_path.read_text(encoding="utf-8"))
        for entry in data.get("terms", []):
            hi = str(entry.get("hi", "")).strip()
            en = str(entry.get("en", "")).strip().lower()
            subj = str(entry.get("subject", "")).strip()
            if hi and en:
                self.terms.append((hi, en, subj))
                self._en_to_hi[en] = hi
                self._hi_to_en[hi] = en

    def normalize(self, text: str) -> str:
        """Append canonical paired HI/EN tokens for matched technical terms."""
        if not text or not text.strip():
            return text
        lower = text.lower()
        additions: List[str] = []
        seen = set()

        def _add(token: str) -> None:
            key = token.lower()
            if key not in seen and key not in lower:
                seen.add(key)
                additions.append(token)

        for hi, en, _ in self.terms:
            if hi in text:
                _add(en)
            if re.search(rf"\b{re.escape(en)}\b", lower):
                _add(hi)

        for alias, en in HINGLISH_ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", lower):
                _add(en)
                hi = self._en_to_hi.get(en)
                if hi:
                    _add(hi)

        if not additions:
            return text.strip()
        return f"{text.strip()} {' '.join(additions)}"


@lru_cache(maxsize=1)
def _default_normalizer() -> BilingualNormalizer:
    return BilingualNormalizer()


def normalize_bilingual_query(text: str) -> str:
    """Convenience helper using the default UPMSP bilingual glossary."""
    return _default_normalizer().normalize(text)
