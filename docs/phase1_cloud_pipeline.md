# Phase 1: Cloud-Only GitHub Actions NotebookLM Pipeline

## 1. Cloud Architecture Overview

This pipeline runs **100% on GitHub Actions (`ubuntu-latest`)** so you never need to install Python, download PDFs, or run CLI commands locally. You edit `content_pipeline/config/sources.yaml` directly in GitHub's web editor and trigger two manual `workflow_dispatch` workflows.

- **Ephemeral raw PDFs**: Downloaded strictly to `/tmp/upmsp_pdfs/<subject>/` inside the runner and discarded when the job ends.
- **Secret hydration**: `NOTEBOOKLM_AUTH_JSON` is read from GitHub Secrets, written to a temporary `0600` file for `notebooklm-py`, never printed, and deleted after the run.
- **Idempotent state**: Only lightweight JSON state (`content_pipeline/state/*.json`), cited Markdown analyses (`content_pipeline/exports/`), and normalized offline APK packs (`mobile/assets/study_packs/`) are committed back to the branch.
- **Safety**: `.github/workflows/android-apk.yml` and existing `mobile/` screens are untouched.

```mermaid
flowchart LR
    A["sources.yaml<br/>(browser-editable)"] --> B["GitHub Actions<br/>upmsp_fetcher.py -> /tmp"]
    B --> C["pdf_validator.py<br/>+ $GITHUB_STEP_SUMMARY"]
    C --> D["content_pipeline/notebook/<br/>auth + 1 notebook/subject"]
    D --> E["unit_analyzer.py &<br/>study_exporter.py"]
    E --> F["pack_bundler.py<br/>mobile/assets/study_packs/"]
    F --> G["Auto-commit lightweight<br/>JSON & state to branch"]
```

## 2. Folder Tree

```text
BoardExam/
├── .github/workflows/
│   ├── android-apk.yml                  # untouched
│   ├── phase1-sync-notebooks.yml        # workflow_dispatch: fetch, validate, sync, upload
│   └── phase1-export-packs.yml          # workflow_dispatch: analyze, export, bundle, tsc
├── docs/phase1_cloud_pipeline.md
├── content_pipeline/
│   ├── __init__.py
│   ├── requirements.txt
│   ├── cli.py
│   ├── config/
│   │   ├── subjects.yaml                # 7 UPMSP 2026-27 subjects, units, sets
│   │   ├── sources.yaml                 # browser-editable PDF URL registry
│   │   └── registry.py
│   ├── collectors/
│   │   └── upmsp_fetcher.py             # auto-discover + download to /tmp/upmsp_pdfs/
│   ├── validators/
│   │   └── pdf_validator.py             # pypdf checks + $GITHUB_STEP_SUMMARY markdown
│   ├── notebook/
│   │   ├── auth.py                      # hydrate NOTEBOOKLM_AUTH_JSON to temp file
│   │   ├── notebook_manager.py          # 1 notebook/subject -> state/notebooks.json
│   │   ├── source_uploader.py           # SHA-256 dedupe + 50-source cap
│   │   ├── unit_analyzer.py             # cited Learning Guide Markdown exports
│   │   └── study_exporter.py            # quiz/flashcards/mindmap/table + checkpoint
│   ├── bundlers/
│   │   ├── pack_normalizers.py
│   │   └── pack_bundler.py
│   ├── state/                           # committed by Actions (no secrets/PDFs)
│   ├── exports/<subject>/analysis/      # committed cited Markdown
│   └── tests/
└── mobile/
    ├── assets/study_packs/
    │   ├── manifest.json
    │   └── <subject>/{mcqs,flashcards,mindmap,topic_frequency}.json
    └── src/services/studyPackLoader.ts
```

## 3. GitHub Secrets Setup

1. Go to **GitHub Repo → Settings → Secrets and variables → Actions → New repository secret**.
2. Name: `NOTEBOOKLM_AUTH_JSON`
3. Value: The raw JSON contents of your `notebooklm-py` `storage_state.json` (exported once from a trusted session; never commit this file).
4. Both workflows automatically hydrate this secret into a temporary file via `content_pipeline/notebook/auth.py` and delete it on exit.

## 4. JSON Schemas

- `content_pipeline/state/notebooks.json`: `{ "<subject_id>": { "notebook_id": "...", "title": "...", "subject_code": "...", "created_at": "..." } }`
- `content_pipeline/state/uploaded_sources.json`: `{ "<subject_id>": { "<sha256>": { "source_id": "...", "name": "...", "category": "...", "uploaded_at": "..." } } }`
- `content_pipeline/state/export_state.json`: `{ "<subject_id>::<type>::<unit_key>": { "status": "completed", "output_path": "...", "updated_at": "..." } }`
- `mobile/assets/study_packs/manifest.json`: `{ "schema_version": "1.0", "generated_at": "...", "subjects": [{ "id", "code", "name", "files", "counts" }] }`
- Per-subject packs: `mcqs.json`, `flashcards.json`, `mindmap.json`, `topic_frequency.json`.

## 5. Stage-by-Stage Checklist

- [x] Branch `feature/phase1-cloud-pipeline` created
- [x] Cloud architecture doc & `.gitignore` secret hygiene
- [ ] Browser-editable `sources.yaml` + `requirements.txt` (with `requests`)
- [ ] Cloud `upmsp_fetcher.py` (`/tmp/upmsp_pdfs/`) & `pdf_validator.py` (`$GITHUB_STEP_SUMMARY`)
- [ ] `content_pipeline/notebook/` (`auth`, `notebook_manager`, `source_uploader`, `unit_analyzer`, `study_exporter`)
- [ ] Cloud CLI (`content_pipeline/cli.py`)
- [ ] Workflows (`phase1-sync-notebooks.yml`, `phase1-export-packs.yml`)
- [ ] Offline `pytest` suite & `npx tsc --noEmit` verification
