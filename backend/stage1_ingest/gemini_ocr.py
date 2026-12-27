"""Gemini bilingual OCR and classification client using google-genai SDK."""

from __future__ import annotations

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from backend.stage2_classify.schema import PageExtraction, build_extraction_prompt

BACKEND_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
DEFAULT_MODEL = "gemini-3.8-flash"


class GeminiQuestionExtractor:
    """Extracts structured bilingual questions from page images via Gemini."""

    def __init__(self, subject: str = "physics", model: str | None = None) -> None:
        load_dotenv(dotenv_path=BACKEND_ENV_PATH)
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(f"GEMINI_API_KEY is not set. Add it to {BACKEND_ENV_PATH}.")
        self.client = genai.Client(api_key=api_key)
        self.model = model or os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        self.prompt = build_extraction_prompt(subject)
        self.schema = PageExtraction.model_json_schema()

    def extract_from_png(self, png_bytes: bytes) -> PageExtraction:
        """Send a single PNG page image to Gemini and parse structured output."""
        encoded = base64.b64encode(png_bytes).decode("utf-8")
        interaction = self.client.interactions.create(
            model=self.model,
            input=[
                {"type": "text", "text": self.prompt},
                {"type": "image", "data": encoded, "mime_type": "image/png"},
            ],
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": self.schema,
            },
        )
        if not interaction.output_text:
            return PageExtraction(questions=[])
        return PageExtraction.model_validate_json(interaction.output_text)
