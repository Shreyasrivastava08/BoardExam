"""Unit tests for the safe SymPy math validator."""

from __future__ import annotations

from rag_backend.validators import validate_answer_math, verify_equation


def test_verify_equation_valid_numeric_and_algebraic() -> None:
    num_ok = verify_equation("5 * 9.8", "49")
    assert num_ok["math_verified"] is True
    assert "verified" in num_ok["verification_note"].lower()

    alg_ok = verify_equation("(a + b)^2", "a^2 + 2*a*b + b^2")
    assert alg_ok["math_verified"] is True
    assert "algebraic" in alg_ok["verification_note"].lower()


def test_verify_equation_rejects_wrong_numeric_calculation() -> None:
    wrong = verify_equation("5 * 9.8", "48")
    assert wrong["math_verified"] is False
    assert "49" in wrong["verification_note"]


def test_validate_answer_math_from_text() -> None:
    ok = validate_answer_math("Using F = m * g, we get 5 * 9.8 = 49 N.")
    assert ok["math_verified"] is True

    bad = validate_answer_math("Using F = m * g, we get 5 * 9.8 = 48 N.")
    assert bad["math_verified"] is False


def test_validate_answer_math_qualitative_fallback_returns_none() -> None:
    qual = validate_answer_math(
        "Refraction occurs because light changes speed when entering a denser medium."
    )
    assert qual["math_verified"] is None
    assert qual["verification_note"]


def test_verify_equation_blocks_unsafe_input() -> None:
    unsafe = verify_equation("__import__('os').system('echo hi')", "0")
    assert unsafe["math_verified"] is None
