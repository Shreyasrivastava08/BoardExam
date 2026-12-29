"""6-level Bloom's Taxonomy tagger and distribution checker (bilingual HI/EN)."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

BLOOM_LEVELS: Tuple[str, ...] = (
    "remember",
    "understand",
    "apply",
    "analyze",
    "evaluate",
    "create",
)

# Ordered highest -> lowest so stronger cognitive verbs win ties.
_LEVEL_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    (
        "create",
        re.compile(
            r"(डिज़ाइन|निर्मित कीजिए|रचना|योजना बनाइए|तैयार कीजिए|प्रस्तावित|"
            r"नया.*बनाइए|सृजन|आलेख बनाइए|समीकरण बनाइए|design|compose|construct|"
            r"formulate|propose|develop|create|write an article|draft a letter)",
            re.IGNORECASE,
        ),
    ),
    (
        "evaluate",
        re.compile(
            r"(मूल्यांकन|समीक्षा|तर्क सहित|न्यायोचित|सिद्ध कीजिए कि|उचित है|"
            r"आलोचना|निष्कर्ष निकालिए|समर्थन|वैधता|evaluate|justify|critique|"
            r"assess|judge|argue|defend|recommend|validate|verify whether)",
            re.IGNORECASE,
        ),
    ),
    (
        "analyze",
        re.compile(
            r"(विश्लेषण|अंतर|तुलना|वर्गीकरण|कारण बताइए|संबंध स्थापित|विभेद|"
            r"व्याख्या कीजिए क्यों|प्रभाव का विश्लेषण|analyze|analyse|compare|"
            r"contrast|differentiate|distinguish|categorize|classify|examine|"
            r"correlate|deduce|break down)",
            re.IGNORECASE,
        ),
    ),
    (
        "apply",
        re.compile(
            r"(गणना|हल कीजिए|ज्ञात कीजिए|मान निकालिए|प्रयोग|उपयोग|व्युत्पन्न|"
            r"निगमन|समाकलन|अवकलन|संतुलित कीजिए|परिवर्तित|calculate|solve|compute|"
            r"find the value|apply|derive|integrate|differentiate|balance the|"
            r"convert|determine|demonstrate)",
            re.IGNORECASE,
        ),
    ),
    (
        "understand",
        re.compile(
            r"(व्याख्या|समझाइए|वर्णन|स्पष्ट कीजिए|अर्थ|सारांश|क्यों होता|"
            r"परिचय|उदाहरण सहित|explain|describe|summarize|summarise|interpret|"
            r"clarify|illustrate|paraphrase|discuss|what is meant by)",
            re.IGNORECASE,
        ),
    ),
    (
        "remember",
        re.compile(
            r"(परिभाषित|परिभाषा|लिखिए|बताइए|नाम|कौन|कब|कहाँ|कितना|सूत्र लिखिए|"
            r"मात्रक|प्रतीक|recall|define|list|state|name|who|when|where|"
            r"identify|mention|match|formula of|unit of)",
            re.IGNORECASE,
        ),
    ),
]


def tag_question(question: Dict[str, Any]) -> str:
    """Return one of the 6 Bloom levels for a question dict."""
    existing = str(question.get("bloom_level") or "").strip().lower()
    if existing in BLOOM_LEVELS:
        return existing

    text = str(question.get("question_text") or question.get("text") or "")
    for level, pattern in _LEVEL_PATTERNS:
        if pattern.search(text):
            return level

    q_type = str(question.get("question_type") or "").lower()
    marks = int(question.get("marks") or 1)
    if q_type == "mcq" or marks <= 1:
        return "remember"
    if marks >= 5:
        return "analyze"
    if marks >= 3:
        return "apply"
    return "understand"


def bloom_distribution(questions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute counts across all 6 levels and flag collapse to <= 2-3 levels."""
    counts: Dict[str, int] = {lvl: 0 for lvl in BLOOM_LEVELS}
    for q in questions:
        counts[tag_question(q)] += 1

    total = len(questions)
    active_levels = sum(1 for v in counts.values() if v > 0)
    collapsed = (total >= 6 and active_levels <= 3) or (3 <= total < 6 and active_levels <= 2)

    if total == 0:
        severity, message = "ok", "No questions provided."
    elif active_levels <= 2 and total >= 3:
        severity = "error"
        message = f"Bloom collapse: only {active_levels}/6 levels covered across {total} questions."
    elif collapsed:
        severity = "warning"
        message = f"Bloom narrow spread: only {active_levels}/6 levels covered across {total} questions."
    else:
        severity = "ok"
        message = f"Healthy Bloom coverage: {active_levels}/6 levels across {total} questions."

    return {
        "counts": counts,
        "total": total,
        "active_levels": active_levels,
        "collapsed": collapsed,
        "severity": severity,
        "message": message,
    }
