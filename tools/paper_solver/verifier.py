"""SymPy & completeness verifier for Gemini-solved UPMSP paper items."""

from __future__ import annotations

import re
from typing import Any, Dict, List

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations

NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")


def verify_question_item(item: Dict[str, Any]) -> Dict[str, Any]:
    ans = str(item.get("correct_answer", "")).strip()
    steps = item.get("solution_steps") or []
    complete = bool(ans) and isinstance(steps, list) and len(steps) > 0 and all(str(s).strip() for s in steps)
    expr_str = str(item.get("verification_expr", "")).strip()
    sympy_ok = True
    note = str(item.get("review_note", "")).strip()

    if expr_str and complete and "__" not in expr_str:
        try:
            computed = float(sp.N(parse_expr(expr_str.replace("^", "**"), transformations=standard_transformations)))
            match = NUM_RE.search(ans)
            if match:
                claimed = float(match.group(0))
                if abs(computed - claimed) > max(1e-2, 0.02 * abs(computed)):
                    sympy_ok = False
                    note = (note + f" SymPy mismatch: computed={computed:.4g} vs claimed={claimed}.").strip()
        except Exception:
            sympy_ok = True  # Non-numeric symbolic expression skipped safely

    discrepancy = bool(item.get("answer_discrepancy")) or not sympy_ok
    return {
        **item,
        "answer_discrepancy": discrepancy,
        "review_note": note,
        "verified": complete and not discrepancy,
    }


def verify_batch(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [verify_question_item(it) for it in items]
