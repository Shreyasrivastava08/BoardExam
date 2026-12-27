# Build Checklist

## Phase 0: Project Setup
- [x] Scaffold directory structure (`docs`, `data`, `backend`, `mobile`)
- [ ] Add sample 2022–2026 UP Board PDFs to `data/raw_pdfs/`
- [ ] Add official 2026–27 UPMSP syllabus & model papers to `data/syllabus/`
- [ ] Create Python virtual environment and install `backend/requirements.txt`
- [ ] Configure environment variables (e.g., `GEMINI_API_KEY`, database URL)

## Stage 0: Automated Paper Fetcher (`backend/stage0_fetch`)
- [x] Create `sources.yaml` with official UPMSP subject codes & Tier 2 portals
- [x] Implement `manifest.py` tracking `data/fetch_manifest.json` and PyMuPDF encryption checks
- [x] Implement Tier 1 & Direct Tier 2 fetcher (`direct_fetcher.py`) with `httpx` + `BeautifulSoup`
- [x] Implement Dynamic Tier 2 fetcher (`browser_fetcher.py`) with headless `playwright`
- [x] Implement Tier 3 bilingual offline sample generator (`sample_generator.py`)
- [x] Implement optional Gemini Notebook sync (`notebook_sync.py`) via `notebooklm-py`
- [x] Add CLI entry script (`backend/run_stage0.py`)
- [x] Support `{subject_code}_{year}_{set_code}.pdf` parsing in `pdf_renderer.py`

## Phase 1: Database Layer (`backend/db`)
- [x] Lock in SQLite (`data/board_exam.db`), Expo (React Native), and Class 12 Physics (70 marks, 3h 15m)
- [x] Define schema: `Paper` and `Question` models in `backend/db/models.py`
- [x] Implement connection helper and DB init script in `backend/db/database.py`

## Phase 2: Stage 1 — Ingest & OCR (`backend/stage1_ingest`)
- [x] Convert PDF pages to images at 200 DPI using PyMuPDF (`fitz`)
- [x] Implement Gemini bilingual (Hindi/English) OCR extractor with Pydantic response schema
- [x] Persist parsed papers and questions to SQLite, skipping already processed PDFs
- [x] Add CLI entry script (`backend/run_phase1.py`)

## Phase 3: Stage 2 — Classify (`backend/stage2_classify`)
- [x] Define UP Board Class 12 Physics chapters, Bloom's Taxonomy, difficulty, and question type schema
- [x] Build syllabus membership check (`is_in_syllabus`)
- [ ] Validate tagging accuracy on a sample paper in `data/raw_pdfs/physics/`

## Phase 4: Stage 3 — Scoring (`backend/stage3_scoring`)
- [x] Extend SQLite models with `QuestionCluster` and nullable `Question.cluster_id` migration
- [x] Generate Sentence-BERT (`all-MiniLM-L6-v2`) embeddings and cluster at cosine similarity >= 0.85
- [x] Implement weighted 2027 probability scoring engine (0–100, High/Medium/Low tiers)
- [x] Implement Gemini bilingual gap-filler for underrepresented syllabus units (`is_synthetic=True`)
- [x] Export ranked clusters to CSV and JSON in `data/output/`
- [x] Add CLI entry script (`backend/run_phase2.py`)

## Phase 5: Stage 4 — Assembly & Export (`backend/stage4_assembly`)
- [x] Encode UPMSP Class 12 Physics 70-mark blueprint (Sections A–E, 3h 15m, internal OR in Section E)
- [x] Build constraint-satisfaction mock paper assembler with graceful relaxation fallback
- [x] Export predicted 2027 mock paper PDF (`data/output/physics_2027_mock_paper.pdf`) with summary page
- [x] Export offline mobile bundle (`data/output/questions_bundle.json`) for Expo app
- [x] Add CLI entry script (`backend/run_phase3.py`) with marks verification table

## Multi-Subject Expansion (All 6 Class 12 Subjects)
- [x] Add `backend/config/subjects.yaml` & `subjects.py` (`physics`, `chemistry`, `biology`, `maths`, `english`, `hindi`)
- [x] Update Stage 0 / Phase 1 / Phase 2 / Phase 3 CLIs to accept `--subject <slug|all>`
- [x] Add language-mode aware prompts (bilingual / EN-only / HI-only) & `--max-pages 12` cap
- [x] Add 70m Science & 100m Maths/English/Hindi blueprints in `blueprint.py`
- [x] Export per-subject bundles (`data/output/bundles/{slug}.json`) & `data/output/subjects_index.json`

## Phase 6: API & Mobile (`backend/api`, `mobile`)
- [ ] Build FastAPI endpoints for sync and live doubt-solving
- [x] Initialize Expo Router (React Native + TypeScript) project in `mobile/`
- [x] Bundle offline `mobile/assets/questions_bundle.json` and AsyncStorage progress persistence
- [x] Build Dashboard, Question Bank (filters + EN/HI toggle + status), and Mock Exam (3h 15m timer) screens
- [x] Upgrade mobile app for all 6 subjects with `SubjectContext` & scoped AsyncStorage progress
- [x] Add offline Audio Revision tab (`expo-audio`), `audio_manifest.json`, mini player, & `docs/audio_setup.md`
