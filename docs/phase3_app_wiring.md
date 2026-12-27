# Phase 3: Offline Packs, Cloud RAG API Wiring & Daily UPMSP Study Loop

## 1. Architecture & Zero-Native-Module Safety

Phase 3 wires Phase 1 NotebookLM study packs and Phase 2 RAG/CSP mock APIs into `mobile/src/` while keeping **zero new native Android/C++ npm dependencies**. Every screen uses only existing packages (`@react-native-async-storage/async-storage`, React Native `Linking`, standard `fetch`, React/RN core) so `.github/workflows/android-apk.yml` stays completely unchanged.

## 2. Navigation & Screen Tree

```text
mobile/src/
├── services/
│   ├── studyPackLoader.ts       # Phase 1 types (untouched)
│   ├── mockEngineClient.ts      # Phase 2 types & review helper (untouched)
│   ├── offlinePackStore.ts      # AsyncStorage hydrator + 151-Physics fallback
│   ├── ragApiClient.ts          # configurable API URL + mocks/doubts/health
│   └── progressSyncQueue.ts     # offline solved-ID queue + auto-flush
├── hooks/
│   └── useExamTimer.ts          # 15m reading + 180m writing live timer
├── components/
│   ├── McqCard.tsx              # instant feedback + bookmarking
│   ├── FlipCard.tsx             # tap-to-flip flashcard
│   ├── OrChoiceGroup.tsx        # internal OR / अथवा selector
│   └── RoutineChecklist.tsx     # daily study loop progress checklist
└── screens/
    ├── DailyLoopScreen.tsx      # home loop: Notebook links, Drill, 2-5:15 Mock, Doubt
    ├── OfflineMcqScreen.tsx     # chapter-wise MCQ drill + accuracy
    ├── FlashcardScreen.tsx      # spaced-review Know It / Review Again
    ├── MockExamScreen.tsx       # 15m reading + 180m writing simulator (Full/Chapter)
    ├── MockReviewScreen.tsx     # step-by-step keys + [Verified] badges + PDF link
    ├── DoubtSolverScreen.tsx    # grounded PYQ doubt solver + offline search
    └── SettingsScreen.tsx       # Render URL override, Test Connection, Notebook links
```

## 3. AsyncStorage Keys
- `@boardexam/pack_version`: manifest version string for non-destructive pack refresh
- `@boardexam/packs/<subject>`: cached offline MCQs + flashcards
- `@boardexam/bookmarks`: bookmarked MCQ IDs
- `@boardexam/flashcard_queue/<subject>`: cards marked for review again
- `@boardexam/sync_queue`: pending solved `{ question_ids, cluster_ids, mock_id, score }`
- `@boardexam/api_url`: user-configured Render FastAPI URL override
- `@boardexam/notebook_urls`: per-subject Gemini Notebook deep links
- `@boardexam/daily_routine`: `{ date, drill_done, mock_done, streak }`

## 4. Backend API Contracts (`rag_backend/api/`)
- `GET /api/v1/health` → `{ status: "ok", ... }`
- `POST /api/v1/mocks/generate` → supports `mode: "full" | "chapter"`, `unit?`, `question_count?`, `solved_question_ids[]`
- `POST /api/v1/progress/mark-solved` → `{ user_id, question_ids[], cluster_ids[], mock_id?, score? }`
- `GET /api/v1/progress/{user_id}` → solved counts per subject/unit, streak stats, weak units
- `POST /api/v1/doubts/ask` → `{ subject, query, unit?, top_k? }` returning grounded step-by-step answer + `citations[]` + `grounded` (falls back gracefully when `GEMINI_API_KEY` is absent)
- `GET /api/v1/mocks/{mock_id}/json` & `GET /api/v1/mocks/{mock_id}/pdf`

## 5. Stage-by-Stage Checklist
- [x] Branch `feature/phase3-app-wiring` created
- [x] Phase 3 wiring plan doc
- [ ] Backend API: chapter mocks, progress GET/POST, grounded doubts endpoint
- [ ] Mobile offline pack store, API client, and progress sync queue
- [ ] Offline MCQ & Flashcard drill screens
- [ ] Timed 2:00–5:15 PM MockExam, Review, and DoubtSolver screens
- [ ] DailyLoop home & Settings screens
- [ ] Backend `pytest` suite & `npx tsc --noEmit` + push branch
