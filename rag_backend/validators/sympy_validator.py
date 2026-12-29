"""Safe SymPy-based numeric and algebraic equivalence validator (no eval)."""

from __future__ import annotations

import re
from typing import Dict, Optional

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
_SAFE_SYMBOLS: Dict[str, object] = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "sqrt": sp.sqrt,
    "log": sp.log, "ln": sp.log, "exp": sp.exp, "abs": sp.Abs,
    "pi": sp.pi, "E": sp.E, "e": sp.E,
}
_FORBIDDEN_RE = re.compile(r"__|import|exec|eval|open|lambda", flags=re.IGNORECASE)
_INLINE_EQ_RE = re.compile(
    r"([A-Za-z0-9_().+\-*/^×÷−][A-Za-z0-9_().+\-*/^×÷− ]{0,80})\s*=\s*([A-Za-z0-9_().+\-*/^×÷−][A-Za-z0-9_().+\-*/^×÷− ]{0,80})"
)
_TRAILING_UNIT_RE = re.compile(
    r"\s+(?:N|J|W|V|A|C|K|Pa|Hz|mol|kg|g|m|cm|mm|km|s|min|hr|ohm|Ω|eV|rad|deg)\.?$"
)
_LEADING_PROSE_RE = re.compile(r"^(?:[A-Za-z]{2,}\s+)+")


def _strip_side(text: str, is_rhs: bool = False) -> str:
    s = text.strip().rstrip(".,;:")
    if is_rhs:
        s = _TRAILING_UNIT_RE.sub("", s).strip()
        # Drop trailing prose word(s) after a numeric literal
        m = re.match(r"^([+\-]?\d+(?:\.\d+)?(?:[eE][+\-]?\d+)?)\s+[A-Za-z]+.*$", s)
        if m:
            s = m.group(1)
    else:
        s = _LEADING_PROSE_RE.sub("", s).strip()
    return s


def _safe_parse(raw: str) -> sp.Expr:
    cleaned = raw.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    cleaned = cleaned.replace("−", "-")
    if not cleaned or len(cleaned) > 120 or _FORBIDDEN_RE.search(cleaned):
        raise ValueError("Expression rejected by safety guard.")
    # Guard against prose words sneaking into SymPy as symbols
    words = re.findall(r"[A-Za-z_]{4,}", cleaned)
    for w in words:
        if w not in _SAFE_SYMBOLS:
            raise ValueError(f"Unsupported identifier: {w}")
    return parse_expr(cleaned, local_dict=dict(_SAFE_SYMBOLS), transformations=_TRANSFORMS, evaluate=True)


def verify_equation(lhs: str, rhs: str, rel_tol: float = 1e-2, abs_tol: float = 1e-2) -> Dict[str, object]:
    """Verify whether `lhs` and `rhs` are numerically or algebraically equivalent."""
    try:
        l_expr = _safe_parse(lhs)
        r_expr = _safe_parse(rhs)
    except Exception as exc:
        return {"math_verified": None, "verification_note": f"Unparseable expression: {exc}"}

    try:
        if not l_expr.free_symbols and not r_expr.free_symbols:
            l_val = float(sp.N(l_expr))
            r_val = float(sp.N(r_expr))
            tol = max(abs_tol, rel_tol * max(abs(l_val), abs(r_val)))
            ok = abs(l_val - r_val) <= tol
            note = (
                f"Numeric equivalence verified ({l_val:.4g} ≈ {r_val:.4g})."
                if ok
                else f"Numeric mismatch: {lhs.strip()} = {l_val:.4g}, not {r_val:.4g}."
            )
            return {"math_verified": ok, "verification_note": note}

        diff = sp.simplify(l_expr - r_expr)
        ok = diff == 0
        note = (
            f"Algebraic equivalence verified ({lhs.strip()} = {rhs.strip()})."
            if ok
            else f"Algebraic mismatch: {lhs.strip()} - ({rhs.strip()}) = {diff}."
        )
        return {"math_verified": ok, "verification_note": note}
    except Exception as exc:
        return {"math_verified": None, "verification_note": f"Verification skipped: {exc}"}


def validate_answer_math(answer_text: Optional[str]) -> Dict[str, object]:
    """Scan an answer for verifiable equations and return math_verified + note."""
    if not answer_text or not answer_text.strip() or "=" not in answer_text:
        return {"math_verified": None, "verification_note": "Qualitative or unparseable answer; no equation verified."}

    for match in _INLINE_EQ_RE.finditer(answer_text):
        lhs = _strip_side(match.group(1), is_rhs=False)
        rhs = _strip_side(match.group(2), is_rhs=True)
        if not lhs or not rhs or not (re.search(r"[\d+\-*/^]", lhs) or re.search(r"[\d+\-*/^]", rhs)):
            continue
        res = verify_equation(lhs, rhs)
        if res["math_verified"] is not None:
            return res

    return {"math_verified": None, "verification_note": "Qualitative or unparseable answer; no equation verified."}
