# LedgR project state

## A. Project overview

LedgR provides voice-first bookkeeping for Indian micro-businesses, initially Telugu-speaking kirana, hardware and repair shops. The theme is Livelihoods and Small Business. The requirements record the submission deadline as 30 November 2026, 11:59 PM IST. Round 2 prioritises dictation into a draft, correction and explicit confirmation, split payments, customer credit and repayments, persistent reporting and keyless Compose on port 3000.

## B. Current development snapshot

Verified 29 November 2026, 22:15 IST. Phase 4 frontend voice interaction, Wispr Flow integration guidance, browser TTS, IndexedDB unfinished-draft persistence and automatic dashboard/history/customer refresh are complete and running on `http://localhost:3000` via Docker Compose. Checkout is `main` at `90e3f4e` with uncommitted Phase 4 frontend and documentation updates ready for final end-to-end verification (`P9-T01`) and submission (`P9-T02`).

## C. Current technology stack

Python 3.13 in Docker, FastAPI, Pydantic, SQLAlchemy Core 2.0.45, Alembic 1.17.2, SQLite and tzdata. Standard-library scrypt and hashed opaque sessions handle identity. React 19.1 with Vite 6, TypeScript 5.8, Tailwind CSS 4, Lucide React, Recharts 2, React Router 7 and Nginx serve the frontend. Client-side voice persistence uses IndexedDB (`ledgr_voice_recovery`) scoped by `business_id` with `localStorage` fallback for widget position and TTS preferences. Browser TTS uses the Web Speech `speechSynthesis` API (`en-IN`, `hi-IN`, `te-IN`) with visual fallback when a locale voice is unavailable. Backend transcript parsing uses deterministic rules and confirmed workspace aliases. No AI or speech provider dependency ships in the backend.

## D. Repository structure

| Path | Purpose |
|---|---|
| backend/app/main.py, database.py, schema.py, product_schema.py | App composition, readiness, engine and schema revisions 0001 and 0002 |
| backend/app/auth.py, common.py, customer_api.py | Scoped sessions, demo seeds, customer records and explicit alias confirmation |
| backend/app/accounting.py, draft_api.py | Journal rules, receipt assembly, revision-bound approval, atomic posting and replay |
| backend/app/parser.py, reports.py | Transcript interpretation, clarification and IST report queries |
| backend/app/catalog.py, voice_queries.py, voice_text.py | Scoped product matching and quantity normalization, read-only voice queries and localized speech strings |
| backend/migrations/, backend/tests/ | Migrations 0001–0002, file-backed tests and API integration cases (21 unittest cases) |
| frontend/src/api.ts, types.ts | Typed API client and shared Phase 4 TypeScript interfaces (drafts, products, inquiries, speech, receipts) |
| frontend/src/App.tsx, main.tsx | Application routing, entry point and auth-gated navigation |
| frontend/src/contexts/AuthContext.tsx, WorkspaceContext.tsx | Session management and shared workspace refresh + voice launcher state |
| frontend/src/hooks/useApi.ts | Generic data-fetching hook with loading, error and refetch |
| frontend/src/lib/utils.ts, wisprFlow.ts, tts.ts, draftStorage.ts | Paise/quantity formatting, explicit approval normalization, Wispr Flow OS guidance, Web Speech TTS helper and workspace-scoped IndexedDB persistence |
| frontend/src/components/AppLayout.tsx, Sidebar.tsx, BottomNav.tsx | Responsive desktop sidebar, mobile bottom nav with More sheet, and shared floating Voice Copilot host |
| frontend/src/components/VoiceCopilot.tsx, voice/DraftPreviewCard.tsx, voice/InquiryCard.tsx | Movable, expandable, semi-transparent floating voice widget, 10 interaction states, clarification/product/customer selectors, inquiry cards and confirmation flow |
| frontend/src/pages/ | WelcomePage, DashboardPage, TransactionsPage, CustomersPage, CustomerDetailPage, LoginPage, RegisterPage |
| frontend/, docker-compose.yml | Frontend build, private backend, localhost port 3000 and named SQLite mount |
| docs/ | Product requirements, architecture, implemented schema and API contracts, test report |

## E. Feature implementation status

| Feature | Status | Evidence |
|---|---|---|
| Keyless Docker and persistent SQLite | TESTED | Built and started backend + frontend cleanly on port 3000 with no `.env` or API keys |
| Authentication, demo isolation, customers and aliases | TESTED | Backend suite + browser Demo launch, Logout, Customer detail & aliases verified |
| Accounting, repayments, drafts and idempotency | TESTED | 21 backend unittests + browser split sale, correction, repayment and replay checks |
| Multilingual transcript parser, catalog and voice queries | TESTED | 21 backend unittests + browser Telugu/Hindi/English sales, product sale, queries |
| Dashboard and history APIs | TESTED | IST date boundaries, paging, revenue unaffected by repayments |
| Welcome screen and demo workspace | TESTED | Browser E2E verified Logout -> Welcome -> Try Demo (`₹0` initial metrics) |
| Movable, expandable, semi-transparent floating voice widget | TESTED | Browser verified drag + reset position, expand/compact sizing, frosted backdrop, 10 states, mobile 390px and desktop 1280px |
| Wispr Flow focused input & OS activation guidance | IMPLEMENTED_UNTESTED | Verified official Wispr Flow docs (`Ctrl+Win` Windows, `Fn` Mac, Flow Keyboard/Bubble Android/iOS); live physical microphone dictation awaits host with Wispr Flow client installed |
| Voice preview, clarification, corrections, confirmation & cancellation | TESTED | Browser verified split sale, contextual corrections, `Rev #1->#2->#3`, explicit voice confirmation (`Save చెయ్యి`), button confirmation, cancellation (`డ్రాఫ్ట్ రద్దయింది`), and product/repayment clarifications |
| Browser TTS (`speech.text` / `speech.locale`) | IMPLEMENTED_UNTESTED | Wired `window.speechSynthesis` with mute/replay and honest missing-voice visual fallback; headless Linux/CI/desktop lacked `te-IN` OS TTS voice (visual fallback verified) |
| Persistent unfinished drafts (IndexedDB) | TESTED | Browser verified `Ramesh bill ₹120 cash` persisted across `page.reload()` with amber indicator dot on floating pill and full draft restoration |
| Auto-refresh across Dashboard, Transactions & Customers | TESTED | Browser verified immediate Dashboard, Recharts bar chart, Transactions list/receipt modal and Customer detail updates after confirmation |
| Offline detection & interrupted-confirm replay | IMPLEMENTED_UNTESTED | Implemented `navigator.onLine` offline banner + IndexedDB `pendingConfirmation` replay with preserved `Idempotency-Key`; automated browser offline/disconnect fault injection pending in `P8-T01`/`P9-T01` |
| Responsive mobile bottom nav & desktop sidebar | TESTED | Browser verified `1280x800` desktop sidebar and `390x844` mobile bottom nav with zero horizontal overflow |
| Stock tracking, multi-item sales, reversals, SMS reconciliation, advanced reporting | DEFERRED | See roadmap |
| Native Android, advanced offline recognition and cloud sync | DEFERRED | Finale |

## F. Architecture and data flow

Nginx proxies same-origin `/api/` requests to FastAPI on port 3000. Opaque cookie sessions resolve a business. `VoiceCopilot` focuses a native `<textarea>` for Wispr Flow insertion or manual typing, routing new transcripts to `POST /api/v1/drafts`, edits/selections/cancellations/restatements (`replace: true`) to `POST /api/v1/drafts/{id}/turns`, and explicit UI button or affirmative voice commands (`APPROVALS`) to `POST /api/v1/drafts/{id}/confirm` with a scoped `Idempotency-Key`. Successful commits trigger `WorkspaceContext.triggerRefresh()`, automatically refetching `DashboardPage`, `TransactionsPage`, `CustomersPage`, and `CustomerDetailPage`. Unfinished draft references, unsent text, and interrupted confirmation payloads persist per `business_id` in IndexedDB (`ledgr_voice_recovery`). See `docs/ARCHITECTURE.md` and `docs/API_REFERENCE.md`.

## G. Database state

Alembic upgrades to revision 0002 at startup. SQLite uses WAL, foreign keys and a five-second busy timeout. Compose mounts `ledgr_data` at `/data` and uses `/data/ledgr.sqlite3`. New demos seed three customers (`Ramesh`, `Suresh`, `Anita`), Ramesh aliases, `Sugar` and `Rice` with Hindi and Telugu aliases, and zero financial postings. Posted product snapshots are immutable alongside journal, transaction, payment, audit and idempotency rows. See `docs/DATABASE_SCHEMA.md`.

## H. API implementation status

Backend APIs and contracts were preserved without modification. Public health and auth routes, scoped customer, alias and catalog routes, draft lifecycle endpoints (`create`, `get`, `turns` with `customer_id` / `product_id` / `replace`, `confirm`, `cancel`), read-only voice queries, transaction history (`method=cash|upi|credit`) and dashboard are implemented and integrated in `frontend/src/api.ts`. OpenAPI is at `/api/openapi.json` and Swagger UI at `/api/docs`. UPI remains `pending_verification`.

## I. Frontend implementation status

Implemented screens: `WelcomePage`, `LoginPage`, `RegisterPage`, `DashboardPage`, `TransactionsPage` (with `All`/`Cash`/`UPI`/`Credit` filters and accessible receipt dialog), `CustomersPage` (debounced search + inline add customer), and `CustomerDetailPage` (aliases, balance, recent transactions, pre-filled repayment trigger). Shared `VoiceCopilot` floating widget supports dragging, expanding/compacting, semi-transparent glass styling, 10 explicit interaction states, Wispr Flow OS shortcut banner, sample transcripts, clarification chips, product quantity display, contextual corrections, `replace: true` restatements, explicit voice/button confirmations, cancellations, inquiry result cards, browser TTS with honest fallback, and IndexedDB persistence. `npx tsc --noEmit`, `npx vite build`, and Docker Compose browser E2E passed.

## J. Wispr Flow and external dependencies

Verified against official Wispr Flow Help Center documentation (`https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation`):
- Wispr Flow runs as a client application on Windows, macOS, Android and iOS, inserting transcribed speech into whichever editable input field is currently focused.
- Officially documented shortcuts: **Windows** push-to-talk `Ctrl + Win`, hands-free `Ctrl + Win + Space`; **macOS** push-to-talk `Fn`, hands-free `Fn + Space`; **Android / iOS** Wispr Flow keyboard or floating Flow Bubble.
- No public REST API, browser JS SDK or programmatic mic-trigger endpoint exists; LedgR therefore focuses the `<textarea>`, displays OS-specific shortcut instructions, avoids fake recording indicators, and provides manual typing/paste plus sample transcripts as fallback.
- Live physical microphone dictation via an installed Wispr Flow client and audible `te-IN` TTS playback remain pending on a host device with microphone permissions, Wispr Flow login, and regional TTS voices installed.

## K. Configuration and environment

Compose starts with `docker compose up -d --build --wait` and no `.env`. `LEDGR_DB_PATH` defaults to `/data/ledgr.sqlite3` in Compose and `backend/data/ledgr.sqlite3` when run directly. Backend tests run via `python -m unittest discover -s tests -v` from `backend/`. Frontend checks run via `npx tsc --noEmit` and `npx vite build` from `frontend/`.

## L. Completed tasks

- P0-T01, P1-T01, P1-T02: Planning, scaffold, Compose startup.
- P1-T03, P2-T01: Storage, auth, isolated demo, customers, aliases, immutable double-entry ledger.
- P4-T01, P4-T02, P4-T03, P7-T01A: Multilingual parser, persisted drafts, product catalog, voice queries, localized speech text, dashboard/history APIs.
- P5-T01, P7-T01: Complete Phase 4 frontend voice widget, Wispr Flow guidance, TTS integration, persistent unfinished drafts, automatic screen refresh, and responsive desktop/mobile UI tested end-to-end in Chromium against `http://localhost:3000`.

## M. Work in progress

Phase 4 frontend voice interaction and integration are complete. No partial edits remain; the workspace is ready for final end-to-end acceptance (`P9-T01`) and live-device Wispr Flow / TTS verification (`P3-T01`).

## N. Pending tasks

1. `P3-T01` live device verification: dictate with installed Wispr Flow client + test audible `te-IN`/`hi-IN` TTS on a configured device.
2. `P8-T01` offline fault-injection verification: test browser offline/network-drop recovery & duplicate confirm replay in browser automation.
3. `P9-T01` final acceptance suite, `docs/ACCOUNTING.md`, `docs/SECURITY.md`, `docs/DEPENDENCIES.md`, `docs/ROADMAP.md`, `README.md`, and clean-clone `docker compose down -v && docker compose up --build`.
4. `P9-T02` pitch PDF, demo video, and GitHub submission.

## O. Known bugs and blockers

- **LEDGR-001.** Sandboxed `docker info` returned access denied on Docker Desktop engine pipe; host execution works normally.
- **LEDGR-003.** Deterministic parser handles documented vocabulary, digit amounts, and regional units (`పావు కిలో`, `అర కిలో`, etc.); spelled-out monetary words and live ASR noise profiles await real-device testing.
- **LEDGR-004 (Resolved).** Fixed `TransactionsPage` filter chips from invalid `sale`/`repayment`/`expense` values (which caused HTTP 422 on `method`) to `All`, `Cash`, `UPI`, and `Credit` matching `GET /api/v1/transactions`.
- **LEDGR-005 (Observation).** On desktop hosts without a `te-IN` or `hi-IN` speech synthesis voice pack installed, browser TTS surfaces `"No te-IN speech voice available on this device; shown visually."` and renders responses visually without falsely claiming audio playback.

## P. Testing and verification

- **PASS**: `python -m unittest discover -s tests -v` in `backend/` (21 tests passed in 2.338s).
- **PASS**: `npx tsc --noEmit` (0 errors) and `npx vite build` (`dist/` built in 4.96s) in `frontend/`.
- **PASS**: `docker compose up -d --build --wait` (both `ledgr-backend-1` and `ledgr-frontend-1` healthy on `http://localhost:3000`, `GET /api/health` -> `{"status":"ok"}`, `GET /` -> HTTP 200).
- **PASS**: Automated headless Chromium browser E2E against `http://localhost:3000` (Welcome/Demo, movable/expandable semi-transparent Voice Copilot, flagship Telugu split sale + 2 corrections + spoken confirmation `Save చెయ్యి`, Telugu sugar quantity sale + cancellation, Hindi repayment + clarification + button confirmation, Today sales & Ramesh credit queries, persistent unfinished draft across `page.reload()`, auto-refresh of Dashboard + Recharts + Transactions + Customers, `1280x800` desktop & `390x844` mobile layouts).
- **NOT_RUN**: Live physical microphone dictation with installed Wispr Flow app, audible `te-IN` device TTS, and browser offline/network-drop fault injection. See `docs/TEST_REPORT.md`.

## Q. Architectural decisions

- Added `WorkspaceContext` (`refreshVersion`, `triggerRefresh`, `openVoice`, `closeVoice`) to decouple confirmed ledger commits in `VoiceCopilot` from screen data refetching across `DashboardPage`, `TransactionsPage`, `CustomersPage`, and `CustomerDetailPage`.
- Added `draftStorage.ts` (IndexedDB keyed by `business_id` with `localStorage` fallback) so unfinished drafts, typed text, and interrupted confirmation `Idempotency-Key` payloads remain strictly isolated per workspace.
- Implemented pointer-capture dragging and `ResizeObserver` viewport clamping on `VoiceCopilot` and `VoiceFab`, anchoring widget size/position within current viewport dimensions across `390px` mobile and `1280px` desktop screens.

## R. Latest changes

Built movable/expandable/semi-transparent `VoiceCopilot`, `DraftPreviewCard`, `InquiryCard`, `wisprFlow.ts`, `tts.ts`, `draftStorage.ts`, and `WorkspaceContext`. Updated `types.ts`, `api.ts`, `utils.ts`, `AppLayout.tsx`, `BottomNav.tsx`, `DashboardPage.tsx`, `TransactionsPage.tsx`, `CustomersPage.tsx`, `CustomerDetailPage.tsx`, and `RegisterPage.tsx`. Fixed compact dialog clipping, header title truncation, invalid transaction filter params (422), non-functional `/voice` / `More` buttons, nested `<main>` landmarks, and viewport resize clamping. Verified with backend unit tests, TypeScript check, Vite build, Docker Compose startup, and Chromium E2E testing. See `CHANGELOG.md` and `docs/TEST_REPORT.md`.

## S. Exact next steps

1. Verify `http://localhost:3000` with live Wispr Flow dictation (`Ctrl + Win` on Windows or `Fn` on Mac) and a host with `te-IN` / `hi-IN` TTS voices installed (`P3-T01`), recording OS/browser/phrase evidence in `docs/TEST_REPORT.md`.
2. Execute browser offline / network-drop confirmation retry verification (`P8-T01`) and clean-clone `docker compose down -v && docker compose up --build` acceptance script (`P9-T01`).
3. Author final submission docs (`README.md`, `docs/ACCOUNTING.md`, `docs/SECURITY.md`, `docs/DEPENDENCIES.md`, `docs/ROADMAP.md`) and produce demo video + pitch deck (`P9-T02`).

## T. Handover summary

Both backend (revision 0002, 21 tests passing) and Phase 4 frontend (movable/expandable floating voice copilot, Wispr Flow guidance, browser TTS, IndexedDB draft recovery, auto-refreshing dashboard/history/customers) are integrated, built, running on `http://localhost:3000` via Docker Compose, and verified in Chromium E2E across desktop and mobile viewports. Preserve server-side integer-paise accounting, workspace isolation, exact revision approval, and truthful Wispr Flow / TTS status reporting during final `P9-T01` acceptance and submission.
