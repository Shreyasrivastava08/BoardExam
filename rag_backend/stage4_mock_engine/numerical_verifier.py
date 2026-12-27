"""Deterministic SymPy numerical & symbolic verifier (strict allowlist, zero eval)."""

from __future__ import annotations

from typing import Callable, Dict, Optional

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from rag_backend.stage4_mock_engine.schemas import AnswerKey, VerificationResult, VerificationSpec

TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
SAFE_FUNCTIONS: Dict[str, object] = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "sqrt": sp.sqrt,
    "log": sp.log, "ln": sp.log, "exp": sp.exp, "abs": sp.Abs,
    "pi": sp.pi, "E": sp.E, "diff": sp.diff, "integrate": sp.integrate,
}


def _safe_parse(expr_str: str, local_syms: Dict[str, object]) -> sp.Expr:
    cleaned = expr_str.strip().replace("^", "**")
    if "__" in cleaned or len(cleaned) > 300:
        raise ValueError("Expression rejected by safety guard.")
    return parse_expr(cleaned, local_dict=local_syms, transformations=TRANSFORMS, evaluate=True)


def verify_spec(
    spec: VerificationSpec, rel_tol: float = 0.01, abs_tol: float = 1e-2
) -> VerificationResult:
    """Verify a numeric or symbolic claim using SymPy without eval()/exec()."""
    if not spec.expression:
        return VerificationResult(status="needs_review", verifier_method="sympy", notes="Empty expression.")
    local_env: Dict[str, object] = dict(SAFE_FUNCTIONS)
    try:
        for name, val in spec.variables.items():
            if not name.isidentifier():
                raise ValueError(f"Invalid variable name: {name}")
            try:
                local_env[name] = float(val)
            except ValueError:
                local_env[name] = sp.Symbol(name)
        computed = _safe_parse(spec.expression, local_env)
        if spec.claimed_numeric_value is not None:
            comp_num = float(sp.N(computed))
            claimed = float(spec.claimed_numeric_value)
            unit_ok = not spec.expected_unit or spec.unit.strip().lower() == spec.expected_unit.strip().lower()
            diff = abs(comp_num - claimed)
            tol = max(abs_tol, rel_tol * abs(comp_num))
            if diff <= tol and unit_ok:
                return VerificationResult(
                    status="verified", verifier_method="sympy",
                    expected_value=str(claimed), computed_value=f"{comp_num:.4g}",
                    notes="Numeric check passed." + (f" Unit: {spec.unit}" if spec.unit else ""),
                )
            note = f"Mismatch: computed={comp_num:.4g} vs claimed={claimed}"
            if not unit_ok:
                note += f" (unit mismatch: {spec.unit} vs {spec.expected_unit})"
            return VerificationResult(
                status="needs_review", verifier_method="sympy",
                expected_value=str(claimed), computed_value=f"{comp_num:.4g}", notes=note,
            )
        if spec.claimed_symbolic_expr:
            claimed_expr = _safe_parse(spec.claimed_symbolic_expr, local_env)
            is_eq = sp.simplify(computed - claimed_expr) == 0
            return VerificationResult(
                status="verified" if is_eq else "needs_review",
                verifier_method="sympy",
                expected_value=str(claimed_expr), computed_value=str(sp.simplify(computed)),
                notes="Symbolic equivalence verified." if is_eq else f"Mismatch: {sp.simplify(computed)} != {claimed_expr}",
            )
        return VerificationResult(status="needs_review", verifier_method="sympy", notes="No claimed value provided.")
    except Exception as exc:
        return VerificationResult(status="needs_review", verifier_method="sympy", notes=f"Parse/verify error: {exc}")


def verify_answer_key(
    answer_key: AnswerKey,
    repair_fn: Optional[Callable[[AnswerKey, VerificationResult], AnswerKey]] = None,
) -> AnswerKey:
    """Verify an AnswerKey; trigger one LLM repair pass on mismatch before finalizing."""
    if not answer_key.is_numerical:
        return answer_key.model_copy(
            update={"verification": VerificationResult(status="not_applicable", verifier_method="none", notes="Non-numerical question.")}
        )
    if answer_key.verification_spec is None:
        return answer_key.model_copy(
            update={"verification": VerificationResult(status="needs_review", verifier_method="none", notes="Missing verification_spec.")}
        )
    result = verify_spec(answer_key.verification_spec)
    if result.status == "needs_review" and repair_fn is not None:
        repaired = repair_fn(answer_key, result)
        if repaired.verification_spec is not None:
            rechecked = verify_spec(repaired.verification_spec)
            return repaired.model_copy(update={"verification": rechecked})
        return repaired.model_copy(update={"verification": result})
    return answer_key.model_copy(update={"verification": result})
