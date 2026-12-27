"""Rule-based noise filter for UPMSP Class 12 Hindi+English exam papers."""

from __future__ import annotations

import re
from typing import List

NOISE_PATTERNS: List[re.Pattern[str]] = [
    re.compile(r"^\s*p\.?\s*t\.?\s*o\.?\s*$", re.IGNORECASE),
    re.compile(r"^\s*(?:turn over|कृपया पन्ना पलटें)\s*$", re.IGNORECASE),
    re.compile(r"^\s*(?:roll\s*no\.?|अनुक्रमांक)[\s:_.\-0-9]*$", re.IGNORECASE),
    re.compile(r"^\s*(?:page|पृष्ठ)\s*\d+\s*(?:of|/)\s*\d+\s*$", re.IGNORECASE),
    re.compile(r"^\s*[-–—]?\s*\d{1,3}\s*[-–—]?\s*$"),
    re.compile(r"^\s*(?:346|347|348|324|316|301|302)\s*\(G[A-G]\)\s*$", re.IGNORECASE),
    re.compile(r"^\s*(?:printed pages|मुद्रित पृष्ठों की संख्या).*$", re.IGNORECASE),
    re.compile(r"^\s*time\s*[:\-]\s*3\s*hours?.*$", re.IGNORECASE),
    re.compile(r"^\s*समय\s*[:\-]\s*3\s*घण्टे.*$", re.IGNORECASE),
    re.compile(r"^\s*(?:note|नोट)\s*[:\-]\s*first 15 minutes.*$", re.IGNORECASE),
]


def is_noise_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    return any(pattern.match(stripped) for pattern in NOISE_PATTERNS)


def clean_exam_text(raw_text: str) -> str:
    """Remove UPMSP headers, footers, roll boxes, P.T.O., and page numbers."""
    kept: List[str] = []
    for line in raw_text.splitlines():
        normalized = re.sub(r"[ \t]+", " ", line).strip()
        if not is_noise_line(normalized):
            kept.append(normalized)
    return "\n".join(kept)
