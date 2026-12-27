"""Offline tests for SymPy numerical/symbolic verifier, bilingual PDF, and JSON export."""

from __future__ import annotations

import json
from pathlib import Path

from rag_backend.stage4_mock_engine.exporter import export_subject_mocks
from rag_backend.stage4_mock_engine.numerical_verifier import verify_answer_key, verify_spec
from rag_backend.stage4_mock_engine.pdf_exporter import export_mock_pdf, render_mock_html
from rag_backend.stage4_mock_engine.schemas import (
    AnswerKey,
    MockPaper,
    MockSection,
    OrSlot,
    Question,
    SolutionStep,
    VerificationSpec,
)


def _weasyprint_available() -> bool:
    try:
        import weasyprint  # noqa: F401
        return True
    except OSError:
        return False


def test_catches_wrong_physics_arithmetic_and_repairs_once() -> None:
    wrong_key = AnswerKey(
        steps=[SolutionStep(step_number=1, explanation="F = m * g", formula_or_equation="5 * 9.8 = 48 N", step_marks=2.0)],
        final_answer="48 N",
        is_numerical=True,
        verification_spec=VerificationSpec(
            variables={"m": "5", "g": "9.8"},
            expression="m * g",
            claimed_numeric_value=48.0,
            unit="N",
            expected_unit="N",
        ),
    )
    repair_calls = []

    def repair_ok(bad: AnswerKey, mismatch) -> AnswerKey:
        repair_calls.append(mismatch.notes)
        return bad.model_copy(
            update={
                "final_answer": "49.0 N",
                "verification_spec": bad.verification_spec.model_copy(update={"claimed_numeric_value": 49.0}),
            }
        )

    fixed = verify_answer_key(wrong_key, repair_fn=repair_ok)
    assert len(repair_calls) == 1
    assert "49" in repair_calls[0]
    assert fixed.verification.status == "verified"

    still_bad = verify_answer_key(wrong_key, repair_fn=lambda bad, _: bad)
    assert still_bad.verification.status == "needs_review"


def test_symbolic_math_verification_without_eval() -> None:
    spec = VerificationSpec(
        variables={"x": "x"},
        expression="diff(x**3 + 2*x, x)",
        claimed_symbolic_expr="3*x**2 + 2",
    )
    res = verify_spec(spec)
    assert res.status == "verified"
    assert res.verifier_method == "sympy"

    bad = verify_spec(spec.model_copy(update={"claimed_symbolic_expr": "3*x**2 + 9"}))
    assert bad.status == "needs_review"


def test_bilingual_html_pdf_and_json_schema_export(tmp_path: Path) -> None:
    ak_verified = verify_answer_key(
        AnswerKey(
            steps=[SolutionStep(step_number=1, explanation="Use F = m*g", formula_or_equation="5 * 9.8 = 49 N", step_marks=5.0)],
            final_answer="49 N",
            is_numerical=True,
            verification_spec=VerificationSpec(variables={"m": "5", "g": "9.8"}, expression="m*g", claimed_numeric_value=49.0, unit="N"),
        )
    )
    ak_theory = verify_answer_key(
        AnswerKey(
            steps=[SolutionStep(step_number=1, explanation="गॉस का नियम लिखें।", step_marks=5.0)],
            final_answer="Total flux = q/epsilon_0",
            is_numerical=False,
        )
    )
    q1 = Question(id="q1", cluster_id="c1", subject="151-Physics", text="Find force for m = 5 kg. बल ज्ञात कीजिए।", marks=5, unit="Mechanics", question_type="long", answer_key=ak_verified)
    q2 = Question(id="q2", cluster_id="c2", subject="151-Physics", text="State Gauss's Law / गॉस का नियम।", marks=5, unit="Electrostatics", question_type="long", answer_key=ak_theory)
    paper = MockPaper(
        paper_id="test-phy-01",
        subject="151-Physics",
        total_marks=70,
        sections=[MockSection(code="E", title="Long Answer", question_type="long", marks_per_question=5, total_marks=5, or_slots=[OrSlot(slot_number=1, marks=5, primary=q1, alternative=q2)])],
        difficulty_summary={"Medium": 2},
        unit_coverage={"Mechanics": 1, "Electrostatics": 1},
    )

    html = render_mock_html(paper)
    assert "बल ज्ञात कीजिए" in html
    assert "OR / अथवा" in html
    assert "[Verified]" in html
    assert "Step-by-Step Answer Key" in html

    if _weasyprint_available():
        pdf_path = export_mock_pdf(paper, output_dir=tmp_path)
        assert pdf_path.exists()
        assert pdf_path.read_bytes().startswith(b"%PDF-")

    manifest_path = export_subject_mocks("151-Physics", [paper], rankings=[], mobile_mocks_dir=tmp_path / "mob", processed_dir=tmp_path / "proc")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["subjects"]["151-Physics"]["verification_scorecard"]["verified"] == 1
    mock_json = tmp_path / "mob" / manifest["subjects"]["151-Physics"]["mocks"][0]
    reloaded = MockPaper.model_validate(json.loads(mock_json.read_text(encoding="utf-8")))
    assert reloaded.paper_id == "test-phy-01"
