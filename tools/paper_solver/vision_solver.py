"""Chunked Gemini PDF vision solver preserving LaTeX, diagrams, and Devanagari."""

from __future__ import annotations

import io
import json
import time
from pathlib import Path
from typing import Any, Callable, Dict, List

from pypdf import PdfReader, PdfWriter

from tools.paper_solver.config import PaperSource

SOLVE_PROMPT = """You are an expert UPMSP Class 12 Board examiner for {subject} ({year} Set {set_code}).
Examine these PDF pages visually (preserving all LaTeX formulas, diagrams, chemical arrows, and Devanagari Hindi).
For EVERY question on these pages:
1. Solve it from FIRST PRINCIPLES independently BEFORE looking at any printed solution key.
2. Compare your independent answer against the PDF's printed key (if present).
3. If they disagree, set "answer_discrepancy": true and explain clearly in "review_note".
Return ONLY a valid JSON array where each element has:
{{
  "q_no": "1(a)",
  "section": "A",
  "question_text": "...",
  "options": ["...", "..."],
  "correct_answer": "...",
  "solution_steps": ["step 1", "step 2"],
  "quick_tip": "...",
  "source_type": "pyq_{year}",
  "pdf_key_answer": "",
  "answer_discrepancy": false,
  "review_note": "",
  "verification_expr": ""
}}"""


def split_pdf_chunks(pdf_path: Path, pages_per_chunk: int = 4) -> List[bytes]:
    reader = PdfReader(str(pdf_path))
    chunks: List[bytes] = []
    for start in range(0, len(reader.pages), pages_per_chunk):
        writer = PdfWriter()
        for page in reader.pages[start : start + pages_per_chunk]:
            writer.add_page(page)
        buf = io.BytesIO()
        writer.write(buf)
        chunks.append(buf.getvalue())
    return chunks


def _default_gemini_call(pdf_bytes: bytes, prompt: str, api_key: str, model: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    for attempt in range(4):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=[types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), prompt],
            )
            return resp.text or "[]"
        except Exception as exc:
            if "429" in str(exc) or "quota" in str(exc).lower():
                time.sleep(2 ** (attempt + 1))
                continue
            raise
    raise RuntimeError("Gemini rate limit exceeded after retries.")


def _parse_json_array(raw: str) -> List[Dict[str, Any]]:
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    start, end = cleaned.find("["), cleaned.rfind("]")
    if start == -1 or end == -1:
        return []
    parsed = json.loads(cleaned[start : end + 1])
    return parsed if isinstance(parsed, list) else []


def solve_pdf_with_vision(
    pdf_path: Path,
    paper: PaperSource,
    api_key: str,
    model: str = "gemini-2.5-flash",
    pages_per_chunk: int = 4,
    caller: Callable[[bytes, str, str, str], str] | None = None,
) -> List[Dict[str, Any]]:
    fn = caller or _default_gemini_call
    prompt = SOLVE_PROMPT.format(subject=paper.subject, year=paper.year, set_code=paper.set_code)
    items: List[Dict[str, Any]] = []
    for chunk in split_pdf_chunks(pdf_path, pages_per_chunk=pages_per_chunk):
        raw = fn(chunk, prompt, api_key, model)
        for row in _parse_json_array(raw):
            row["subject"] = paper.subject
            row["year"] = paper.year
            row["set_code"] = paper.set_code
            row["source_url"] = paper.url
            items.append(row)
    return items
