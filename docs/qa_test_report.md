# End-to-End QA Audit Report (Phases 1–3)

Date: 2026-12-28  
Branch: `feature/phase3-app-wiring`

## 1. Pass / Fail Scorecard

| Area | Status | Details |
| --- | --- | --- |
| Workflow YAML Syntax | **PASS** | `android-apk.yml`, `phase1-sync-notebooks.yml`, `phase1-export-packs.yml`, `phase2-rag-pipeline.yml`, `ci-test-all.yml` all parse cleanly via `yaml.safe_load` |
| Config & Mark Sums | **PASS** | All 7 UPMSP subjects in `subjects.yaml` and `blueprints.yaml` sum strictly to **70** (Physics, Chemistry, Biology) or **100** (Math, English, Hindi, General Hindi) |
| Secret Hygiene (`git ls-files`) | **PASS (with note)** | Zero `.env`, cookies, auth JSON, `.notebooklm/`, or `.sqlite` files tracked. Note: pre-existing legacy PDFs under `data/` from `main` remain untouched |
| Phase 1 (`content_pipeline/tests`) | **PASS** | 10/10 passed (encrypted, >200 MB, >50 sources, zero-text scan, SHA-256 dedupe, `NOTEBOOKLM_AUTH_JSON` hydration, export checkpoint/resume, pack bundler) |
| Phase 2 (`rag_backend/tests`) | **PASS** | 14/14 passed total across Phase 2 & 3 (noise filter, bilingual `OR` segmentation, hybrid Bloom's BiLSTM, cosine `>= 0.85` dedup, Physics 6/6/8/30/20 + 4 `OR` pairs, Math 100-mark CSP, cluster-level exclusion, SymPy verifier & repair, bilingual HTML/JSON export) |
| Phase 3 FastAPI (`TestClient`) | **PASS** | `/health`, `/blueprints/{subject}`, `/topics/high-probability/{subject}`, `/mocks/generate` (`full` & `chapter`), `/progress/mark-solved`, `/progress/{user_id}`, `/mocks/{id}/pdf` (`application/pdf` & `404`), `/doubts/ask` (grounded retrieval fallback) |
| Mobile Static (`tsc`, `expo-doctor`) | **PASS (19/20)** | `npx tsc --noEmit` exit `0`; `package-lock.json` unchanged; zero new native npm packages; `expo-doctor` 19/20 (1 pre-existing warning about `android/` + `app.json` sync in non-CNG project) |
| Cloud QA Workflow | **PASS** | Added `.github/workflows/ci-test-all.yml` (`workflow_dispatch` + `pull_request`) running Phase 1, Phase 2/3 backend (with WeasyPrint/Noto fonts), Mobile (`npm ci`, `tsc`, `expo-doctor`, YAML), and publishing a summary table |

## 2. Bugs Found & Fixed During Phases 1–3 QA

1. **`rag_backend/stage1_ingestion/question_segmenter.py`**: Removed trailing `$` anchor from `MARKS_RE` so marks like `[5]` are still parsed when sub-parts `(a)` follow on subsequent lines.
2. **`rag_backend/tests/test_qa_edge_cases.py`**: Added explicit tests for exact `151-Physics` section mark breakdown (`[6, 6, 8, 30, 20]`), cluster-level duplicate exclusion in `solve_mock_paper`, and `GET /api/v1/mocks/{mock_id}/pdf` streaming `application/pdf` / `404`.
3. **`.github/workflows/ci-test-all.yml`**: Added unified cloud QA workflow so all checks run on `ubuntu-latest` without local installs.

## 3. Remaining Manual / Live-Credential Items

- Add GitHub Secrets (`NOTEBOOKLM_AUTH_JSON` for Phase 1; optional `GEMINI_API_KEY` for Phase 2 gap-fill, solution generation, and LLM-synthesized doubts).
- Populate direct PDF URLs in `content_pipeline/config/sources.yaml` via GitHub's web editor.
- Confirm binary WeasyPrint PDF generation on `ubuntu-latest` when triggering `ci-test-all.yml` / `phase2-rag-pipeline.yml` (Windows local environment lacks GTK `libgobject-2.0-0`).
- Optionally remove legacy committed PDFs under `data/` if desired for repository size hygiene.
- Deploy `rag_backend/` via Render Blueprint (`render.yaml`), trigger **Build Android Release APK**, and paste the Render URL + Gemini Notebook links in the app's **Settings** screen.
