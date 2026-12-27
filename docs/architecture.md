# UP Board Exam Intelligence — Master Architecture

## Overview
End-to-end pipeline to ingest UPMSP (UP Board) previous-year question papers (2022–2026), classify questions against the 2026–27 official syllabus, score question recurrence/probability using semantic clustering, assemble constraint-based mock papers, and serve insights to a mobile app.

## Directory Layout
- `docs/` — Architecture spec and phase-by-phase checklist
- `data/raw_pdfs/` — Source UP Board PDFs organized by subject (e.g., `physics/2025_347JZ.pdf`)
- `data/syllabus/` — Official 2026–27 UPMSP syllabus and model papers
- `data/output/` — Exported JSON payloads for the mobile app and generated mock paper PDFs
- `backend/db/` — SQLite/PostgreSQL models and database connection management
- `backend/stage1_ingest/` — PDF-to-image conversion and Gemini bilingual (Hindi/English) OCR
- `backend/stage2_classify/` — Chapter mapping, Bloom's Taxonomy, and difficulty tagging
- `backend/stage3_scoring/` — Sentence-BERT clustering and recurrence probability engine
- `backend/stage4_assembly/` — Constraint-based mock paper builder and PDF export
- `backend/api/` — FastAPI service for live doubt-solving and mobile app sync
- `mobile/` — Expo (React Native) or Capacitor Android app

## Pipeline Flow
1. **Stage 1 — Ingest (`stage1_ingest`)**
   - Render PDF pages to high-DPI images.
   - Run Gemini bilingual OCR (Hindi + English) to extract structured question items, marks, question numbers, and paper codes.
2. **Stage 2 — Classify (`stage2_classify`)**
   - Align each extracted question to the 2026–27 UPMSP chapter/unit blueprint.
   - Tag Bloom's Taxonomy level (Remember, Understand, Apply, Analyze, Evaluate, Create) and difficulty (Easy, Medium, Hard).
3. **Stage 3 — Score (`stage3_scoring`)**
   - Generate multilingual embeddings using Sentence-BERT.
   - Cluster near-duplicate and repeated concepts across 2022–2026 papers.
   - Compute recurrence and exam-probability scores per cluster and chapter.
4. **Stage 4 — Assemble (`stage4_assembly`)**
   - Build mock papers respecting UPMSP blueprint constraints (total marks, section breakdown, chapter weightage, difficulty mix).
   - Export printable PDFs and mobile-ready JSON to `data/output/`.
5. **API & Mobile (`api`, `mobile`)**
   - FastAPI endpoints serve synced question banks, mock papers, and live doubt-solving.
   - Mobile client consumes JSON bundles from `data/output/` and syncs via the API.

## Locked Decisions
- **Database:** SQLite stored at `data/board_exam.db`
- **Mobile:** Expo (React Native)
- **First Target:** UP Board Class 12 Physics (70 theory marks, 3h 15m)
- **OCR / Classification Model:** Gemini (`gemini-3.8-flash`) via `google-genai` SDK (`interactions.create`) with Pydantic JSON schema output

## Database Schema (`backend/db/models.py`)
- **`papers`**: `id`, `subject`, `year`, `set_code`, `file_path` (unique), `processed_at`
- **`questions`**: `id`, `paper_id` (FK → `papers.id`), `question_no`, `text_en`, `text_hi`, `marks`, `chapter`, `bloom_level`, `difficulty`, `question_type`, `is_in_syllabus`
