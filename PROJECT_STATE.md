# LedgR project state

## A. Project overview

LedgR provides voice-first bookkeeping for Indian micro-businesses, initially Telugu-speaking kirana, hardware and repair shops. The theme is Livelihoods and Small Business. The requirements record the submission deadline as 30 November 2026, 11:59 PM IST. Round 2 prioritises dictation into a draft, correction and explicit confirmation, split payments, customer credit and repayments, persistent reporting and keyless Compose on port 3000.

## B. Current development snapshot

Verified 30 November 2026, 07:42 IST. Phase 5 is implemented and passed automated review checks on the isolated Compose instance at http://127.0.0.1:3031. Checkout is main at 5611a5b with uncommitted Phase 4 follow-up and Phase 5 changes. The regular site and ledger on port 3000 were left intact. The live Wispr Flow and device TTS release gate remains open.

## C. Current technology stack

Python 3.13 in Docker, FastAPI, Pydantic, SQLAlchemy Core 2.0.45, Alembic 1.17.2, SQLite and tzdata. Standard-library scrypt and hashed opaque sessions handle identity. React 19.1 with Vite 6, TypeScript 5.8, Tailwind CSS 4, Lucide React, Recharts 2, React Router 7 and Nginx serve the frontend. Client-side voice persistence uses IndexedDB (`ledgr_voice_recovery`) scoped by `business_id` with `localStorage` fallback for widget position and TTS preferences. Browser TTS uses the Web Speech `speechSynthesis` API (`en-IN`, `hi-IN`, `te-IN`) with visual fallback when a locale voice is unavailable. Backend transcript parsing uses deterministic rules and confirmed workspace aliases. No AI or speech provider dependency ships in the backend.

## D. Repository structure

| Path | Purpose |
|---|---|
| backend/app/main.py, database.py, schema.py, product_schema.py | App composition, readiness, engine and schema revisions 0001 and 0002 |
| backend/app/auth.py, common.py, customer_api.py | Scoped sessions, demo seeds, customer records and explicit alias confirmation |
| backend/app/accounting.py, draft_api.py | Journal rules, receipt assembly, revision-bound approval, atomic posting and replay |
| backend/app/parser.py, reports.py | Transcript interpretation, clarification and IST report queries |
| backend/app/number_normalization.py | Original and normalised transcript representations, multilingual number composition, INR words, decimal forms and non-monetary context |
| backend/app/catalog.py, voice_queries.py, voice_text.py | Scoped product matching and quantity normalization, read-only voice queries and localized speech strings |
| backend/migrations/, backend/tests/ | Migrations 0001–0002, file-backed tests and API integration cases (36 unittest cases) |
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
| Multilingual transcript parser, catalog and voice queries | TESTED | Spoken and written amount fixtures, all ten reported transcripts, and browser cash/UPI split previews |
| Dashboard and history APIs | TESTED | IST date boundaries, paging, revenue unaffected by repayments |
| Welcome screen and demo workspace | TESTED | Browser E2E verified Logout -> Welcome -> Try Demo (`₹0` initial metrics) |
| Movable, expandable, semi-transparent floating voice widget | TESTED | Browser verified drag + reset position, expand/compact sizing, frosted backdrop, 10 states, mobile 390px and desktop 1280px |
| Wispr Flow focused input & OS activation guidance | IMPLEMENTED_UNTESTED | Verified official Wispr Flow docs (`Ctrl+Win` Windows, `Fn` Mac, Flow Keyboard/Bubble Android/iOS); live physical microphone dictation awaits host with Wispr Flow client installed |
| Voice preview, clarification, corrections, confirmation & cancellation | TESTED | Browser verified split sale, contextual corrections, `Rev #1->#2->#3`, explicit voice confirmation (`Save చెయ్యి`), button confirmation, cancellation (`డ్రాఫ్ట్ రద్దయింది`), and product/repayment clarifications |
| Browser TTS (`speech.text` / `speech.locale`) | IMPLEMENTED_UNTESTED | Wired `window.speechSynthesis` with mute/replay and honest missing-voice visual fallback; headless Linux/CI/desktop lacked `te-IN` OS TTS voice (visual fallback verified) |
| Persistent unfinished drafts (IndexedDB) | TESTED | Browser verified `Ramesh bill ₹120 cash` persisted across `page.reload()` with amber indicator dot on floating pill and full draft restoration |
| Auto-refresh across Dashboard, Transactions & Customers | TESTED | Browser verified immediate Dashboard, Recharts bar chart, Transactions list/receipt modal and Customer detail updates after confirmation |
| Offline detection and interrupted-confirm replay | TESTED | Browser verified offline controls, failed draft restore retry, stale revision refresh, and exact-key replay after a lost commit response and reload. |
| Responsive mobile bottom nav & desktop sidebar | TESTED | Browser verified `1280x800` desktop sidebar and `390x844` mobile bottom nav with zero horizontal overflow |
| Phase 5 assistant, reversals, simulated SMS, inventory, reminder preview and offline recovery | TESTED | API and browser feature tests in docs/TEST_REPORT.md |
| Multi-item sales, live bank settlement and advanced reporting | DEFERRED | Outside the implemented Phase 5 scope |
| Native Android, advanced offline recognition and cloud sync | DEFERRED | Finale |

## F. Architecture and data flow

Nginx proxies same-origin `/api/` requests to FastAPI on port 3000. Opaque cookie sessions resolve a business. `VoiceCopilot` focuses a native `<textarea>` for Wispr Flow insertion or manual typing, routing new transcripts to `POST /api/v1/drafts`, edits/selections/cancellations/restatements (`replace: true`) to `POST /api/v1/drafts/{id}/turns`, and explicit UI button or affirmative voice commands (`APPROVALS`) to `POST /api/v1/drafts/{id}/confirm` with a scoped `Idempotency-Key`. Successful commits trigger `WorkspaceContext.triggerRefresh()`, automatically refetching `DashboardPage`, `TransactionsPage`, `CustomersPage`, and `CustomerDetailPage`. Unfinished draft references, unsent text, and interrupted confirmation payloads persist per `business_id` in IndexedDB (`ledgr_voice_recovery`). See `docs/ARCHITECTURE.md` and `docs/API_REFERENCE.md`.

## G. Database state

Alembic upgrades to revision 0005 at startup. SQLite uses WAL, foreign keys and a five-second busy timeout. Compose mounts `ledgr_data` at `/data`. New demos seed three customers and Sugar and Rice with regional aliases, and zero financial postings. Phase 5 adds immutable reversal and stock movement records and separate simulated SMS evidence. Tracking is opt-in per product. See docs/DATABASE_SCHEMA.md.

## H. API implementation status

Existing draft, confirmation and ledger contracts remain compatible. Draft previews can include `total_inferred: true` when the unambiguous cash and UPI amounts supply the total, and the widget shows how it was calculated. Spoken amounts use the existing integer-paise fields. OpenAPI is at `/api/openapi.json` and Swagger UI at `/api/docs`. UPI remains `pending_verification`.

## I. Frontend implementation status

Implemented screens: `WelcomePage`, `LoginPage`, `RegisterPage`, `DashboardPage`, `TransactionsPage` (with `All`/`Cash`/`UPI`/`Credit` filters and accessible receipt dialog), `CustomersPage` (debounced search + inline add customer), and `CustomerDetailPage` (aliases, balance, recent transactions, pre-filled repayment trigger). Shared `VoiceCopilot` floating widget supports dragging, expanding/compacting, semi-transparent glass styling, 10 explicit interaction states, Wispr Flow OS shortcut banner, sample transcripts, clarification chips, product quantity display, contextual corrections, `replace: true` restatements, explicit voice/button confirmations, cancellations, inquiry result cards, browser TTS with honest fallback, and IndexedDB persistence. `npx tsc --noEmit`, `npx vite build`, and Docker Compose browser E2E passed.

## J. Wispr Flow and external dependencies

Verified against official Wispr Flow Help Center documentation (`https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation`):
- Wispr Flow runs as a client application on Windows, macOS, Android and iOS, inserting transcribed speech into whichever editable input field is currently focused.
- Officially documented shortcuts: **Windows** push-to-talk `Ctrl + Win`, hands-free `Ctrl + Win + Space`; **macOS** push-to-talk `Fn`, hands-free `Fn + Space`; **Android / iOS** Wispr Flow keyboard or floating Flow Bubble.
- LedgR focuses a textarea for documented client insertion and supplies OS guidance, manual typing or paste, and sample transcripts. It uses no Wispr service endpoint or programmatic recording trigger.
- Live physical microphone dictation via an installed Wispr Flow client and audible `te-IN` TTS playback remain pending on a host device with microphone permissions, Wispr Flow login, and regional TTS voices installed.

## K. Configuration and environment

Compose starts with `docker compose up -d --build --wait` and no `.env`. `LEDGR_DB_PATH` defaults to `/data/ledgr.sqlite3` in Compose and `backend/data/ledgr.sqlite3` when run directly. Backend tests run via `python -m unittest discover -s tests -v` from `backend/`. Frontend checks run via `npx tsc --noEmit` and `npx vite build` from `frontend/`.

## L. Completed tasks

- P0-T01, P1-T01, P1-T02: Planning, scaffold, Compose startup.
- P1-T03, P2-T01: Storage, auth, isolated demo, customers, aliases, immutable double-entry ledger.
- P4-T01, P4-T02, P4-T03, P7-T01A: Multilingual parser, persisted drafts, product catalog, voice queries, localized speech text, dashboard/history APIs.
- P5-T01, P7-T01: Complete Phase 4 frontend voice widget, Wispr Flow guidance, TTS integration, persistent unfinished drafts, automatic screen refresh, and responsive desktop/mobile UI tested end-to-end in Chromium against `http://localhost:3000`.

## M. Work in progress

P9-T01A release stabilization addresses the findings in docs/AUDIT_REPORT.md. Feature development is frozen. The local app is on port 3000 with its existing volume.

P5-T02–P5-T08 are implemented and verified for independent review. Start with backend/tests/test_phase5.py and docs/API_REFERENCE.md. The operational UI entry points are the Voice Copilot, /inventory and /reconciliation.

P4-T08 is tested. Unnamed, fully paid voice bills remain walk-in sales with no customer record. Generic descriptions no longer trigger customer creation. All 40 backend tests and both browser viewports passed. Credit and repayment still need a customer account.

P4-T07 is tested on the isolated port 3031 stack. A spoken sale can suggest a new customer name. Reviewing and adding the customer updates the draft revision, and bill approval remains separate. All 39 backend tests, TypeScript, and both Edge viewport runs passed.

P4-T06 is tested and deployed on the isolated port 3031 stack. Billed-and-paid phrasing now previews the total, cash and remaining credit. Unmatched credit customers must be resolved before approval. All 37 backend tests and both Edge viewport runs passed.

P4-T05 is complete. Previously the parser only folded Unicode digits and missed the shopping and tender cues. The reusable number normaliser now runs before classification and extraction, with clarification for ambiguous inputs. Browser coverage checks the ₹200/₹100/₹100/₹0 preview and the inferred-total note.

P4-T04 automated acceptance is complete. The physical-device gate is still open. Windows lists Wispr Flow in the Start menu, but microphone capture, client sign-in and audible regional TTS were not verified. The configured isolated stack is available on port 3031.

## N. Pending tasks

1. P3-T01 and P4-T04 require actual Wispr microphone insertion and audible Telugu/Hindi TTS. Record evidence with the checklist in docs/TEST_REPORT.md before closing Phase 4.
2. P9-T01 completes release acceptance and documentation. Reuse the isolated Compose suite and retain the existing merchant volume.
3. P9-T02 covers the pitch PDF, demo video and GitHub submission.

## O. Known bugs and blockers

- **LEDGR-001.** Sandboxed `docker info` returned access denied on Docker Desktop engine pipe; host execution works normally.
- **LEDGR-003.** The spoken-number defect is fixed for the tested English, Telugu, Hindi and Romanised forms. Unfamiliar or ambiguous wording can still require clarification. Microphone and recognition quality under noise need real-device tests.
- **LEDGR-004 (Resolved).** Fixed `TransactionsPage` filter chips from invalid `sale`/`repayment`/`expense` values (which caused HTTP 422 on `method`) to `All`, `Cash`, `UPI`, and `Credit` matching `GET /api/v1/transactions`.
- **LEDGR-005 (Observation).** On desktop hosts without a `te-IN` or `hi-IN` speech synthesis voice pack installed, browser TTS surfaces `"No te-IN speech voice available on this device; shown visually."` and renders responses visually without falsely claiming audio playback.

## P. Testing and verification

- **PASS**: `python -m unittest discover -s tests -v` in `backend/` (21 tests passed in 2.338s).
- **PASS**: `npx tsc --noEmit` (0 errors) and `npx vite build` (`dist/` built in 4.96s) in `frontend/`.
- **PASS**: `docker compose up -d --build --wait` (both `ledgr-backend-1` and `ledgr-frontend-1` healthy on `http://localhost:3000`, `GET /api/health` -> `{"status":"ok"}`, `GET /` -> HTTP 200).
- **PASS**: Automated headless Chromium browser E2E against `http://localhost:3000` (Welcome/Demo, movable/expandable semi-transparent Voice Copilot, flagship Telugu split sale + 2 corrections + spoken confirmation `Save చెయ్యి`, Telugu sugar quantity sale + cancellation, Hindi repayment + clarification + button confirmation, Today sales & Ramesh credit queries, persistent unfinished draft across `page.reload()`, auto-refresh of Dashboard + Recharts + Transactions + Customers, `1280x800` desktop & `390x844` mobile layouts).
- **Current PASS**. All 22 backend tests and TypeScript check passed. The Vite Docker build passed with its bundle-size warning. The Playwright suite passed at 1280×800 and 390×844, including stale error recovery, offline draft restore, lost-response exact replay and persisted totals after recreation.
- **P4-T05 PASS**. 36 backend tests including all ten supplied transcripts, TypeScript and keyless Docker rebuild. The browser passed at 1280×800 and 390×844 with the original spoken-number text and visible split paise values.
- **NOT_RUN**. Live microphone dictation and actual device playback. See docs/TEST_REPORT.md.

## Q. Architectural decisions

- Added `WorkspaceContext` (`refreshVersion`, `triggerRefresh`, `openVoice`, `closeVoice`) to decouple confirmed ledger commits in `VoiceCopilot` from screen data refetching across `DashboardPage`, `TransactionsPage`, `CustomersPage`, and `CustomerDetailPage`.
- Added `draftStorage.ts` (IndexedDB keyed by `business_id` with `localStorage` fallback) so unfinished drafts, typed text, and interrupted confirmation `Idempotency-Key` payloads remain strictly isolated per workspace.
- Implemented pointer-capture dragging and `ResizeObserver` viewport clamping on `VoiceCopilot` and `VoiceFab`, anchoring widget size/position within current viewport dimensions across `390px` mobile and `1280px` desktop screens.

## R. Latest changes

Built movable/expandable/semi-transparent `VoiceCopilot`, `DraftPreviewCard`, `InquiryCard`, `wisprFlow.ts`, `tts.ts`, `draftStorage.ts`, and `WorkspaceContext`. Updated `types.ts`, `api.ts`, `utils.ts`, `AppLayout.tsx`, `BottomNav.tsx`, `DashboardPage.tsx`, `TransactionsPage.tsx`, `CustomersPage.tsx`, `CustomerDetailPage.tsx`, and `RegisterPage.tsx`. Fixed compact dialog clipping, header title truncation, invalid transaction filter params (422), non-functional `/voice` / `More` buttons, nested `<main>` landmarks, and viewport resize clamping. Verified with backend unit tests, TypeScript check, Vite build, Docker Compose startup, and Chromium E2E testing. See `CHANGELOG.md` and `docs/TEST_REPORT.md`.

## S. Exact next steps

1. For independent Phase 5 review run `python -m unittest discover -s tests -v` from backend and `npx tsc --noEmit` from frontend. Expect 49 passing backend tests and no TypeScript errors.
2. Follow the isolated Compose commands in docs/TEST_REPORT.md, appending `--restart` to the browser test command. Expect both viewports to pass with state preserved across container recreation.
3. Run the manual dictation and audible TTS checklist against a fresh demo. Update P3-T01 and P4-T04 after recording device evidence. For WhatsApp, review the prefilled message and contact selection on the target device.

## T. Handover summary

Browser-to-ledger acceptance passed in isolated Compose, including the network-loss paths. Targeted fixes retain unsent text and pending approvals, preserve other legs of a split repayment, and resolve query candidates through scoped IDs. Phase 4 remains open until actual microphone dictation and audible TTS are witnessed.

Spoken-number normalisation is verified through the browser and API. The backend keeps the submitted transcript separate from the normalised text, and revision-bound approval still controls all financial writes. See the P4-T05 results in docs/TEST_REPORT.md.

## 2026-11-30 audit stabilization handover

- P1-01 through P1-04 address punctuation in statement drafts, explicit approval, recoverable credit clarification, single-tender corrections, utility expenses, comma-separated names and regional units. The existing accounting engine remains authoritative.
- P1-05 and P1-06 add a scoped repayment customer picker, nameless history choices, a generic repayment shortcut and a registration language selector. P1-07 adds opt-in canonical HTTPS origin handling. P1-09 bounds concurrent scrypt hashing to one operation per worker.
- P1-08 essentials include date controls, report customer names, in-receipt reversal, customer alias and reminder actions, inventory price inputs, duplicate catalogue-name protection, mobile bottom spacing, settings and scoped JSON export. Remaining items are transaction free-text search, dashboard date presets and expanded charts/lists, and CSV export. They are deferred under feature freeze.
- P0-04 ships a separately selectable synthetic shop and an explicitly approved reset. Old demo journals remain in SQLite after session rotation. P0-03 textual guides, README and a draft pitch PDF are present. The demo recording and publication remain open.
- P0-01 local Compose startup is available at http://127.0.0.1:3000. Existing in-progress changes are still in the working tree. Publication and final source/originality review remain open. P0-02 live microphone dictation and audible Telugu/Hindi playback remain NOT_RUN.

Next handover step: open docs/DEMO_SCRIPT.md and follow the timed flow with a signed-in Wispr Flow installation on the running local stack. Record the actual mixed-language transcript and whether Telugu and Hindi are audible in docs/TEST_REPORT.md. Then record and verify the demo video duration, review the patch and organiser rules, and obtain publication authorization. For local regression from the root, run `cd backend` then `python -m unittest discover -s tests` and expect 55 passes. The isolated browser test command is recorded in docs/TEST_REPORT.md.

Final local evidence: 55 backend tests, TypeScript, keyless localhost Compose, and isolated Edge at 1280×800 and 390×844 passed. Edge verified persisted receipts across container recreation. The mobile smoke verified sample setup, profile edit and data export, receipt reversal, price conversion, unnamed repayment selection and approved reset. The pitch PDF has six rendered pages and selectable text.

## Product-level re-audit

The new product brief reopens scoped Round 2 work. Start with the isolated browser route audit, close actionable P0 gaps in interface language and exact voice acceptance, and preserve the existing approval and ledger design. Track full-product gaps separately.

## Product audit implementation handover

The scoped product review adds the shared interface dictionary in frontend/src/lib/interfaceLanguage.tsx. Existing authenticated workspace locale now drives navigation, core screens, document language and copilot controls independently of recognition and TTS preferences. The parser now accepts the exact reviewed Telugu/English approval, goods-purchased vocabulary and more quantity expressions. Explicit advance or prepayment terms produce a read-only localized unsupported response before sale/repayment inference. Reminder previews became editable and use only the reviewed text in the external link.

Evidence is in docs/PRODUCT_AUDIT.md, docs/UI_UX_AUDIT.md, docs/MULTILINGUAL_AUDIT.md, docs/TEST_REPORT.md and docs/FINAL_READINESS.md. Validation included 58 backend tests, TypeScript and 32 desktop/mobile screenshots from synthetic demo workspaces. The normal app listens on port 3000 and the isolated Edge test stack listens on 3031. There are no schema or runtime dependency changes. Uncommitted prior work remains in the working tree.

Next: use docs/DEMO_SCRIPT.md on a signed-in Wispr Flow device with Telugu and Hindi speech voices. Run the exact transcripts, observe the microphone and audio, and enter device model, browser/OS, actual transcript and playback outcome in docs/TEST_REPORT.md. Local rerun uses `cd backend; python -m unittest discover -s tests` (expect 58). Browser checks use Python 3.14 and the Playwright target path in docs/TEST_REPORT.md. Continue localization of secondary UI and native accessibility only after recording remaining release gates. Customer advances require a separate liability design before any accounting implementation.

Final product audit acceptance passed for keyless Compose, desktop/mobile Edge with isolated container recreation, and dashboard/copilot bounds across all ten requested widths. Device playback and signed-in microphone checks still govern submission readiness.

## Feature completion follow-up

Prioritize scoped catalogue search, customer name editing and database-backed dashboard summaries. Keep ledger postings and schema intact. Verify the changed interactions alongside the existing voice suite.

### Feature completion handover

Changed customer_api.py, inventory.py, api.ts, CustomerDetailPage.tsx, InventoryPage.tsx, DashboardPage.tsx and interfaceLanguage.tsx. The customer name update preserves customer identity, confirmed aliases, receivable and history. Inventory search resolves catalogue labels and aliases in the same workspace. Dashboard uses date-scoped recent receipts and actual tracked low-stock quantities. No schema, ledger or dependency changes.

Validation: 59 backend tests, TypeScript and frontend production build passed. Final desktop/mobile Edge acceptance passed with isolated container recreation, and the mobile smoke covered rename and inventory search. Reproduce with `python -m unittest discover -s tests` in backend and the Python 3.14 Playwright commands in docs/TEST_REPORT.md. Next, run the independent financial regression and follow docs/DEMO_SCRIPT.md with a signed-in Wispr Flow installation and regional TTS voices. Unfinished scope includes full translations, phone/merchant profile editing, product metadata editing, advanced assistant context/analytics and advances.

The final responsive sweep passed on the three changed routes across 320–1920 px. Updated production Compose is available on port 3000.

## Final financial regression

Feature work is frozen. Run the existing backend and isolated browser suites, verify the exact spoken-word correction sequence and exercise rollback, scoping and approval edge cases. Use synthetic workspaces only.

### Financial regression handover

The simulated SMS importer could match non-UPI credit and could store NUMBER from an incomplete reference label. It now requires explicit UPI and a digit-bearing reference before matching or writing a row. No posted ledger rows, accounting formulas, UI, dependencies or migrations changed.

62 backend tests, TypeScript, the production build, keyless Compose and desktop/mobile Edge passed. The exact typed-transcript scenario posted two balanced transactions and verified ₹500 revenue, ₹270 cash, ₹200 recorded/pending UPI and ₹30 outstanding. Existing isolated volumes were retained. See docs/REGRESSION_REPORT.md for the red/green test history.

Next, do the device gate in docs/DEMO_SCRIPT.md, enter observed outcomes in docs/TEST_REPORT.md and run the clean-source Docker submission checks. Backend command is `python -m unittest discover -s tests` from backend and expects 62 passes. Browser command and Python 3.14 dependency are in docs/REGRESSION_REPORT.md and docs/TEST_REPORT.md. Feature development remains frozen.

## Final release verification

Preparing a source-only candidate from the current local HEAD. The release check will rebuild with lockfile-based frontend dependencies, use a separate Compose project and new SQLite volume, and leave the merchant stack and volume intact.

### Release verification handover

The local release candidate is based on main at 5e844ea with release docs and the frontend npm ci Dockerfile in the working tree. Verified a tracked-source archive plus the Dockerfile overlay, no .env or installed local dependencies, a full registry/no-cache build, and automatic plain-up image creation in a second isolated project. Isolated Edge and full volume persistence passed. The merchant stack on port 3000 remains healthy, and isolated volumes were retained without containers running.

**NOT_READY** for submission. Anonymous GitHub verified public main at b0c740e, older than the local candidate. Use the precise staging, commit, normal push and anonymous post-check commands in docs/RELEASE_REPORT.md. Run docs/DEMO_SCRIPT.md on a supported signed-in Wispr device and record both regional speech outcomes in docs/TEST_REPORT.md. Verify the public/unlisted video and organiser originality criteria. After publication, run `git clone https://github.com/sushanth005/LedgR.git` into an empty location and `docker compose up` from the clone. Expect LedgR and a healthy API on 3000 when that port is free. Keep optional feature work frozen.

## Cloud deployment preparation

Implement optional PostgreSQL with equivalent write serialization and database immutability, while retaining the default SQLite Compose path. Add Render and Vercel configuration and test against an isolated PostgreSQL instance where available.

### Cloud deployment handover

Optional PostgreSQL uses psycopg, verified TLS, BIGINT paise and a transaction-scoped advisory lock for writes and migrations. Existing SQLite constraints and data remain compatible. Backend container startup uses `python -m app.server`. `render.yaml` and `frontend/vercel.json` provide deployment settings. The Vercel proxy uses a reserved placeholder until the actual Render host is known. Opaque session cookies remain database-backed, with a configured exact HTTPS origin in cloud. No external AI service or signing key was added.

Local verification passed 65 backend tests, TypeScript/Vite, isolated SQLite Edge desktop/mobile with restart, and TLS PostgreSQL 17 accounting, isolation, immutable updates, certificate verification and restart. No actual provider deployment was made. Next follow docs/DEPLOYMENT.md to create a Neon staging branch and Render service, then replace the proxy destination in frontend/vercel.json and deploy Vercel. Verify `/api/health` at both public URLs and refresh the dashboard before accepting the hosted release. Keep the local no-.env Compose path available.
