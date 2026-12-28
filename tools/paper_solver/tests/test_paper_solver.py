"""Offline unit tests for tools/paper_solver (all booklets + discrepancy flagging)."""

from __future__ import annotations

import json
from pathlib import Path

from pypdf import PdfWriter

from tools.paper_solver.cli import main as cli_main
from tools.paper_solver.config import PaperSource
from tools.paper_solver.exporters import export_markdown_booklet, merge_into_study_pack
from tools.paper_solver.verifier import verify_batch
from tools.paper_solver.vision_solver import solve_pdf_with_vision


def _make_tiny_pdf(path: Path) -> Path:
    w = PdfWriter()
    w.add_blank_page(width=200, height=200)
    with path.open("wb") as fh:
        w.write(fh)
    return path


def test_exports_set_subject_master_index_and_pack(tmp_path: Path) -> None:
    pdf = _make_tiny_pdf(tmp_path / "2026_set346DU.pdf")
    paper = PaperSource(
        subject="151-Physics", year="2026", set_code="DU",
        url="https://example.invalid/346du.pdf", filename="2026_set346DU_solutions.pdf",
    )
    fake_json = json.dumps([
        {
            "q_no": "1(a)", "section": "A",
            "question_text": "Compute F = 5 * 9.8 N",
            "options": ["48 N", "49 N", "50 N", "45 N"],
            "correct_answer": "48 N",
            "solution_steps": ["F = m * g", "5 * 9.8 = 49 N"],
            "quick_tip": "Use g = 9.8 m/s²",
            "source_type": "pyq_2026",
            "pdf_key_answer": "48 N",
            "answer_discrepancy": False,
            "review_note": "",
            "verification_expr": "5 * 9.8",
        }
    ])
    verified = verify_batch(solve_pdf_with_vision(pdf, paper, api_key="dummy", caller=lambda *_: fake_json))
    assert verified[0]["answer_discrepancy"] is True
    assert verified[0]["verified"] is False

    solved_root = tmp_path / "solved"
    md = export_markdown_booklet(paper, verified, solved_dir=solved_root)
    assert md.exists()
    assert (solved_root / "151-Physics_ALL_SETS.md").exists()
    assert (solved_root / "ALL_SUBJECTS_MASTER_SOLVED.md").exists()
    index_text = (solved_root / "INDEX.md").read_text(encoding="utf-8")
    assert "flagged discrepancies" in index_text

    pack = merge_into_study_pack("151-Physics", verified, packs_dir=tmp_path / "packs")
    merged = json.loads(pack.read_text(encoding="utf-8"))
    assert merged["mcqs"][0]["year"] == "2026"
    assert merged["mcqs"][0]["set_code"] == "DU"


def test_zero_arg_cli_requires_gemini_key_gracefully(monkeypatch, capsys) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("tools.paper_solver.cli.get_gemini_api_key", lambda: "")
    rc = cli_main([])
    assert rc == 1
    assert "GEMINI_API_KEY" in capsys.readouterr().out
