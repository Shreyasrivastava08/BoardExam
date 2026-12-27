# Phase 2: Cloud-Only RAG & Constraint-Based Mock Test Backend

## 1. Architecture Overview

Phase 2 implements a 4-stage Python RAG & CSP mock assembly pipeline under `rag_backend/` plus a lightweight FastAPI cloud service and Render/Docker deployment config. Heavy OCR (`tesseract-ocr` `eng+hin`), CPU-only PyTorch, Sentence-BERT, and Gemini gap-filling run **100% in GitHub Actions**—no local installs required.

```mermaid
flowchart LR
    S1["Stage 1: Ingestion<br/>OCR (eng+hin) + Noise Filter<br/>+ BERT Segmenter"] --> S2["Stage 2: Tagging<br/>Unit BERT + Bloom BiLSTM<br/>+ Difficulty"]
    S2 --> S3["Stage 3: Dedup & Gap-Fill<br/>MiniLM Cosine >= 0.85<br/>+ Gemini Few-Shot"]
    S3 --> S4["Stage 4: Mock Engine<br/>CSP Backtracking + Forward Check<br/>+ Offline Export"]
    S4 --> API["FastAPI Cloud Service<br/>(Render / Docker)"]
    S4 --> MOB["mobile/assets/mock_banks/<br/>Offline APK Fallback"]
```

## 2. Folder Tree

```text
BoardExam/
├── .github/workflows/phase2-rag-pipeline.yml
├── docs/phase2_rag_backend.md
├── render.yaml
├── rag_backend/
│   ├── __init__.py
│   ├── cli.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── config/
│   │   ├── blueprints.yaml       # exact 70-mark & 100-mark UPMSP rules
│   │   └── blueprints.py
│   ├── stage1_ingestion/
│   │   ├── ocr_extractor.py      # pdf2image + pytesseract (eng+hin)
│   │   ├── noise_filter.py       # strips headers, footers, P.T.O., roll boxes
│   │   └── question_segmenter.py # BERT boundary model + deterministic rules
│   ├── stage2_tagging/
│   │   ├── unit_classifier.py    # syllabus unit BERT/embedding classifier
│   │   ├── bloom_classifier.py   # rules + PyTorch BiLSTM (6 levels)
│   │   ├── difficulty_classifier.py
│   │   └── training/
│   │       ├── train_bert_tagger.py
│   │       └── train_bilstm_bloom.py
│   ├── stage3_dedup_gapfill/
│   │   ├── embedder.py           # paraphrase-multilingual-MiniLM-L12-v2
│   │   ├── deduplicator.py       # cosine >= 0.85 cluster + 2027 ranking
│   │   └── gap_filler.py         # optional GEMINI_API_KEY few-shot filler
│   ├── stage4_mock_engine/
│   │   ├── schemas.py            # Pydantic v2 models
│   │   ├── csp_solver.py         # backtracking + forward checking + MRV
│   │   └── exporter.py           # mobile/assets/mock_banks/<subject>/
│   ├── api/
│   │   ├── main.py
│   │   ├── storage.py            # SQLite/JSON solved-ID progress store
│   │   ├── routes_mocks.py
│   │   └── routes_topics.py
│   └── tests/
└── mobile/src/services/mockEngineClient.ts
```

## 3. Core Pydantic Schemas (`rag_backend/stage4_mock_engine/schemas.py`)
- `Question`: `{ id, cluster_id, subject, text, marks, unit, question_type, bloom_level, difficulty, source_refs[], is_synthetic, confidence }`
- `QuestionCluster`: `{ cluster_id, canonical_id, frequency, years[], sets[], question_ids[] }`
- `OrSlot`: `{ slot_number, marks, primary, alternative }`
- `MockSection`: `{ code, title, question_type, marks_per_question, total_marks, questions[], or_slots[] }`
- `MockPaper`: `{ paper_id, subject, total_marks, total_minutes, reading_minutes, writing_minutes, negative_marking, sections[], difficulty_summary, unit_coverage }`
- `MockRequest`: `{ subject, user_id?, solved_question_ids[], difficulty_ratios, tolerance, allow_synthetic_fill }`

## 4. UPMSP Blueprints Summary
- Global: `195 min` (`15` reading + `180` writing), `negative_marking: 0.0`, default split `30% Easy / 50% Medium / 20% Hard`.
- **Practical (70 theory marks)**: `151-Physics` (A: 6×1, B: 6×1, C: 4×2, D: 10×3, E: 4×5 with 4 internal `OR` pairs = 8 distinct questions), `152-Chemistry` (70), `153-Biology` (70).
- **Non-Practical (100 theory marks)**: `131-Math`, `117-English`, `101-Hindi`, `102-General-Hindi`.

## 5. Cloud Deployment Plan
- **GitHub Actions**: `.github/workflows/phase2-rag-pipeline.yml` (`workflow_dispatch`, CPU-only PyTorch, `tesseract-ocr`, `tesseract-ocr-hin`, `poppler-utils`, auto-commits lightweight JSON outputs).
- **Render (1-click free tier)**: `render.yaml` deploys `rag_backend/Dockerfile` running `uvicorn rag_backend.api.main:app`.
- **Secrets**: `GEMINI_API_KEY` stored only in GitHub Secrets / Render env vars; never logged or committed.

## 6. Stage-by-Stage Checklist
- [x] Branch `feature/phase2-rag-backend` created
- [ ] Architecture doc & `.gitignore` hardening
- [ ] UPMSP blueprints (`blueprints.yaml`, `blueprints.py`) & `requirements.txt`
- [ ] Stage 1 ingestion (`ocr_extractor`, `noise_filter`, `question_segmenter`)
- [ ] Stage 2 tagging (`unit_classifier`, `bloom_classifier`, `difficulty_classifier`, `training/`)
- [ ] Stage 3 dedup & gap-fill (`embedder`, `deduplicator`, `gap_filler`)
- [ ] Stage 4 mock engine (`schemas`, `csp_solver`, `exporter`)
- [ ] FastAPI service, `Dockerfile`, `render.yaml`, `mockEngineClient.ts`
- [ ] CLI, `.github/workflows/phase2-rag-pipeline.yml`, `pytest` suite
- [ ] Verify `pytest`, `npx tsc --noEmit`, and push branch
