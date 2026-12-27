# Phase 1: UPMSP Class 12 NotebookLM Automation & Offline Study Pack Pipeline

## 1. Architecture Overview

Phase 1 introduces a standalone, resumable content pipeline under `content_pipeline/` that converts UPMSP Class 12 (2026–27) syllabus PDFs, model papers, and regional past-year question papers (PYQs) into cited study analyses and offline-ready JSON study packs bundled directly into `mobile/assets/study_packs/`.

**Key design principles:**
- **Strict subject isolation**: One dedicated NotebookLM notebook per UPMSP subject code. Subjects are never mixed.
- **Preflight safety**: Every PDF is validated with `pypdf` before upload (encryption, 200 MB file cap, 50-source notebook cap, zero-text scan check).
- **Idempotency & quota resilience**: Runtime state files track notebook IDs, SHA-256 uploaded source hashes, and completed export tasks so runs can stop on 5-hour/weekly compute caps and resume safely via `--subject` and `--limit`.
- **Zero-regression mobile integration**: Existing `mobile/` screens and `.github/workflows/android-apk.yml` remain untouched; offline packs live in `mobile/assets/study_packs/` with a typed reader at `mobile/src/services/studyPackLoader.ts`.

```mermaid
flowchart LR
    A["Raw PDFs<br/>data/raw/&lt;subject&gt;/"] --> B["Preflight Validator<br/>pypdf checks"]
    B --> C["NotebookLM Pipeline<br/>1 notebook/subject"]
    C --> D["Unit Analysis<br/>Cited Markdown"]
    C --> E["Studio Exports<br/>Quiz / Cards / Map / CSV"]
    E --> F["Pack Bundler<br/>Normalize & Validate"]
    F --> G["mobile/assets/study_packs/<br/>Offline APK Bundle"]
```

## 2. Folder Tree

```text
BoardExam/
├── docs/
│   └── phase1_notebook_pipeline.md
├── content_pipeline/
│   ├── __init__.py
│   ├── requirements.txt
│   ├── cli.py
│   ├── config/
│   │   ├── subjects.yaml
│   │   └── registry.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── state_store.py
│   │   └── scaffold.py
│   ├── collectors/
│   │   ├── __init__.py
│   │   └── upmsp_fetcher.py
│   ├── validators/
│   │   ├── __init__.py
│   │   └── pdf_validator.py
│   ├── notebooklm_pipeline/
│   │   ├── __init__.py
│   │   ├── notebook_manager.py
│   │   ├── source_uploader.py
│   │   ├── unit_analyzer.py
│   │   └── study_exporter.py
│   ├── bundlers/
│   │   ├── __init__.py
│   │   ├── pack_normalizers.py
│   │   └── pack_bundler.py
│   ├── data/raw/<subject>/{syllabus,model_papers,pyqs}/   # gitignored
│   ├── state/                                             # gitignored
│   ├── exports/<subject>/{analysis,artifacts}/            # gitignored
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_pdf_validator.py
│       ├── test_notebook_pipeline.py
│       ├── test_export_checkpoint.py
│       └── test_pack_bundler.py
└── mobile/
    ├── assets/study_packs/
    │   ├── manifest.json
    │   └── <subject>/{mcqs,flashcards,mindmap,topic_frequency}.json
    └── src/services/studyPackLoader.ts
```

## 3. JSON Schemas

### Runtime State (`content_pipeline/state/`, gitignored)
- `validation_report.json`: `{ generated_at, max_file_mb, max_sources, subjects: { "<id>": { count, valid_count, exceeds_limit, files: [{ path, category, size_mb, pages, encrypted, zero_text, ok, issues[] }] } } }`
- `notebooks.json`: `{ "<subject_id>": { "notebook_id": "nb_...", "title": "...", "created_at": "..." } }`
- `uploaded_sources.json`: `{ "<subject_id>": { "<sha256>": { "source_id": "src_...", "path": "...", "uploaded_at": "..." } } }`
- `export_state.json`: `{ "<subject_id>::<artifact_type>::<unit_key>": { "status": "completed|failed", "output_path": "...", "updated_at": "..." } }`

### Offline Mobile Study Packs (`mobile/assets/study_packs/<subject>/`)
- `manifest.json`: `{ schema_version, generated_at, subjects: [{ id, code, name, files: { mcqs, flashcards, mindmap, topic_frequency }, counts }] }`
- `mcqs.json`: `{ subject, generated_at, items: [{ id, unit, question, options[], answer_index, explanation, citation? }] }`
- `flashcards.json`: `{ subject, generated_at, items: [{ id, unit, front, back, citation? }] }`
- `mindmap.json`: `{ subject, generated_at, title, root: { id, label, children[] } }`
- `topic_frequency.json`: `{ subject, generated_at, rows: [{ topic, unit, frequency, years[], sets[], notes? }] }`

## 4. Stage-by-Stage Checklist

- [x] Branch setup (`feature/phase1-notebook-pipeline`) & repo inspection
- [ ] Architecture doc (`docs/phase1_notebook_pipeline.md`) & `.gitignore` hardening
- [ ] Subject registry (`subjects.yaml`, `registry.py`) & `scaffold` command
- [ ] Optional `upmsp_fetcher.py` with retry/timeout fallback
- [ ] `pdf_validator.py` with encryption, size, source-count, and zero-text checks
- [ ] NotebookLM wrappers (`notebook_manager`, `source_uploader`, `unit_analyzer`, `study_exporter`)
- [ ] Quota checkpoint/resume tracking (`export_state.json`, `--subject`, `--limit`)
- [ ] Offline normalizer & bundler (`pack_normalizers`, `pack_bundler`)
- [ ] Typed mobile loader (`mobile/src/services/studyPackLoader.ts`)
- [ ] Unified CLI (`content_pipeline/cli.py`)
- [ ] Offline `pytest` suite & `npx tsc --noEmit` verification
