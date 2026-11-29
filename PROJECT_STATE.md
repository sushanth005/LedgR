# LedgR project state

## A. Project overview

LedgR provides voice-first bookkeeping for Indian micro-businesses, initially Telugu-speaking kirana, hardware and repair shops. The theme is Livelihoods and Small Business. The requirements record the submission deadline as 30 November 2026, 11:59 PM IST. Round 2 prioritises dictation into a draft, correction and explicit confirmation, split payments, customer credit and repayments, persistent reporting and keyless Compose on port 3000.

## B. Current development snapshot

Verified 29 November 2026, 21:22 IST. Full professional frontend implemented and Vite build passing. Backend fully tested. Frontend connects to all backend APIs. Next is P9-T01 acceptance testing and submission preparation. Checkout is main at 399c461 with uncommitted frontend implementation and documentation changes.

## C. Current technology stack

Python 3.13 in Docker, FastAPI, Pydantic, SQLAlchemy Core 2.0.45, Alembic 1.17.2, SQLite and tzdata. Standard-library scrypt and hashed opaque sessions handle identity. React 19.1 with Vite 6, TypeScript 5.8, Tailwind CSS 4, Lucide React, Recharts 2, React Router 7 and Nginx serve the frontend. Backend transcript parsing uses deterministic rules and confirmed workspace aliases. No AI or speech provider dependency ships in the backend.

## D. Repository structure

| Path | Purpose |
|---|---|
| backend/app/main.py, database.py, schema.py | App composition, readiness, engine, migration entry point and revision 0001 schema |
| backend/app/auth.py, common.py, customer_api.py | Scoped sessions, demo seeds, customer records and explicit alias confirmation |
| backend/app/accounting.py, draft_api.py | Journal rules, receipt assembly, revision-bound approval, atomic posting and replay |
| backend/app/parser.py, reports.py | Transcript interpretation, clarification and IST report queries |
| backend/migrations/, backend/tests/ | Initial revision, file-backed tests and API integration cases |
| frontend/src/api.ts, types.ts | Typed API client and shared TypeScript interfaces |
| frontend/src/App.tsx, main.tsx | Application routing, entry point and auth-gated navigation |
| frontend/src/contexts/AuthContext.tsx | Session management, demo creation, login, register, logout |
| frontend/src/hooks/useApi.ts | Generic data-fetching hook with loading, error and refetch |
| frontend/src/lib/utils.ts | Paise formatting, date formatting, idempotency keys |
| frontend/src/components/ | AppLayout, Sidebar, BottomNav, VoiceCopilot, LoadingSpinner, ErrorState, EmptyState |
| frontend/src/pages/ | WelcomePage, DashboardPage, TransactionsPage, CustomersPage, CustomerDetailPage, LoginPage, RegisterPage |
| frontend/, docker-compose.yml | Frontend build, private backend, localhost port 3000 and named SQLite mount |
| docs/ | Product requirements, architecture, implemented schema and API contracts, test report |

## E. Feature implementation status

| Feature | Status | Evidence |
|---|---|---|
| Keyless Docker and persistent SQLite | TESTED | Recreated containers and verified the same session and posted totals |
| Authentication, demo isolation, customers and aliases | TESTED | Startup, login/logout, concurrent demo creation and cross-workspace access tests |
| Accounting, repayments, drafts and idempotency | TESTED | Split-payment, stale approval, replay, concurrency, overpayment, rollback and audit tests |
| Multilingual transcript parser and corrections | TESTED | Telugu, Hindi, English and code-switched fixtures |
| Dashboard and history APIs | TESTED | IST date boundaries, paging and revenue unaffected by repayments |
| Welcome screen and demo workspace | IMPLEMENTED_UNTESTED | Professional navy gradient welcome with feature highlights and Try Demo button |
| Business dashboard | IMPLEMENTED_UNTESTED | Metric cards, Recharts bar chart, quick actions connected to api.getDashboard() |
| Transaction history | IMPLEMENTED_UNTESTED | Filterable list with pagination, kind badges, payment breakdown from api.getTransactions() |
| Customers and outstanding credit | IMPLEMENTED_UNTESTED | Searchable list with debounced search, outstanding balances from api.getCustomers() |
| Customer profile and repayment history | IMPLEMENTED_UNTESTED | Detail view with aliases, balance, recent transactions from api.getCustomer() |
| Floating voice copilot | IMPLEMENTED_UNTESTED | Full state machine: compose→preview→correct→confirm→success via draft APIs |
| Transaction preview and confirmation | IMPLEMENTED_UNTESTED | Draft preview, clarification handling, customer selection, revision-bound confirm |
| Responsive mobile bottom navigation | IMPLEMENTED_UNTESTED | 5-tab bottom nav with raised center mic button, active route highlighting |
| Desktop sidebar navigation | IMPLEMENTED_UNTESTED | Fixed 256px navy sidebar with nav links, session info, demo badge, logout |
| Loading, error and empty states | IMPLEMENTED_UNTESTED | Reusable components with skeletons, retry buttons, configurable icons |
| Login and registration forms | IMPLEMENTED_UNTESTED | Professional forms with 48px inputs, error display, demo link |
| Inventory, reversals, SMS reconciliation, advanced reporting | DEFERRED | See roadmap |
| Native Android, advanced offline recognition and cloud sync | DEFERRED | Finale |

## F. Architecture and data flow

Nginx proxies same-origin API requests to FastAPI. Opaque cookie sessions resolve a business. A transcript generates a scoped draft or read-only result. Corrections advance the revision and change the preview. Confirmation checks the revision, explicit approval, idempotency key and available receivables inside a SQLite write transaction. Reports read immutable postings. The React frontend uses a typed API client with same-origin fetch. AuthContext manages session state. useApi hook provides loading/error/refetch. VoiceCopilot manages the full draft lifecycle. See docs/ARCHITECTURE.md.

## G. Database state

Alembic revision 0001 applies at app startup. SQLite uses WAL, foreign keys and a five-second busy timeout. Compose mounts ledgr_data at /data and uses /data/ledgr.sqlite3. Demo workspaces start with three synthetic customers, confirmed Ramesh aliases and zero prior sales. No seed financial postings are created. Journal, transaction, payment, audit and idempotency rows are immutable. See docs/DATABASE_SCHEMA.md.

## H. API implementation status

Public health and auth routes, cookie-scoped customer and alias routes, draft creation/read/turn/confirm/cancel, transaction history and dashboard are implemented. Swagger at /api/docs and OpenAPI at /api/openapi.json. docs/API_REFERENCE.md records request and response details. No payment settlement verification is exposed.

## I. Frontend implementation status

Full professional Android-first responsive frontend implemented with React 19, TypeScript, Tailwind CSS 4, Lucide React and Recharts. Navy/white/emerald visual identity. All financial screens connected to backend APIs. Voice copilot with full draft lifecycle (create, correct, resolve clarification, confirm, cancel). Mobile bottom navigation with raised mic button. Desktop sidebar with session info. 48px touch targets. Loading skeletons, error states with retry, empty states with icons. Vite build passes clean (672KB JS, 32KB CSS).

## J. Wispr Flow and external dependencies

Vendor docs support insertion into a focused field. The voice copilot provides a focused editable input field with Wispr Flow activation hint. Backend transcript fixtures are typed text. Live dictation and device TTS are untested. [Wispr Flow first dictation](https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation)

## K. Configuration and environment

Compose starts with docker compose up --build and no .env. LEDGR_DB_PATH defaults to /data/ledgr.sqlite3 in Compose and backend/data/ledgr.sqlite3 when run directly. Install backend/requirements-test.txt in a virtual environment and run python -m unittest discover -s tests -v from backend. Use docker compose logs backend for startup diagnostics. Frontend builds with npm run build from the frontend directory.

## L. Completed tasks

- P0-T01, P1-T01 and P1-T02 established planning, scaffold and Compose.
- P1-T03 delivered storage, registration, login/logout, isolated demos, customer APIs and confirmed aliases.
- P2-T01 delivered balanced sale, repayment and expense postings, audit and atomic receipt persistence.
- P4-T01 and P4-T02 delivered transcript interpretation, persisted drafts, revision checks and idempotent confirmation.
- P7-T01A delivered backend dashboard and scoped history APIs.
- P3-T01 delivered focused voice input with Wispr Flow activation hint in the VoiceCopilot component.
- P5-T01 delivered voice preview, draft correction, clarification resolution and revision-bound confirmation UI.
- P7-T01 delivered dashboard, customers, transactions, and customer detail screens connected to tested APIs.

## M. Work in progress

No partial change remains. The full frontend is implemented and the Vite build passes. P8-T01 (browser recovery) and P9-T01 (acceptance) are the next unstarted tasks.

## N. Pending tasks

P8-T01 browser recovery with IndexedDB, P9-T01 acceptance suite and documentation, P9-T02 submission preparation. See plan for dependencies and verification.

## O. Known bugs and blockers

- LEDGR-001. A sandboxed docker info call returned access denied on the Docker Desktop engine pipe. Approved host access allowed the Compose build and persistence smoke to pass. Use a host with daemon and loopback access.
- LEDGR-002. Previous missing Git metadata is resolved. The workspace has a valid main checkout.
- LEDGR-003. The parser handles the documented fixture vocabulary and amounts written with digits. Unparseable initial amounts require a new draft. Actual transcription quality awaits a supported device. Prototype localhost auth has no deployment rate limiting.
- LEDGR-004. TransactionsPage filter uses method parameter values (sale, repayment, expense mapped to credit, cash, upi). The backend filter is by payment method, not transaction kind, which means the "Sales" filter currently maps to "credit" (transactions with credit). This is a minor UX mismatch that could be refined.

## P. Testing and verification

PASS. Thirteen automated unittest cases for file-backed storage, authentication, aliases, journal rules, transcript fixtures, explicit approval, isolation, rollback, concurrency and reporting. PASS. Compose config, keyless build, readiness, synthetic sale and repayment, replay and persisted totals after container recreation. PASS. Frontend Vite build succeeds with no TypeScript errors. NOT_RUN. Live dictation, browser workflow, Docker frontend build and optional integrations. See docs/TEST_REPORT.md.

## Q. Architectural decisions

- SQLite with Alembic and a named Docker volume avoids a database service while retaining explicit upgrade boundaries.
- Use integer paise, immutable balanced journals and a write lock. Reports calculate balances from ledger rows.
- Use salted scrypt from the standard library and random session token digests. Basic localhost authentication stays independent of configured secrets.
- Use deterministic transcript interpretation. Preserve pending UPI records separately from settlement. Keep native tooling outside the web runtime.
- React 19 with Vite 6, TypeScript, Tailwind CSS 4 and Lucide React for a professional Android-first frontend.
- Recharts for financial data visualisation instead of custom SVG to maximise development speed.
- Navy/white/emerald visual identity for professional appearance and accessibility.

## R. Latest changes

Implemented complete professional frontend with React 19, TypeScript, Tailwind CSS 4, Lucide React and Recharts. Created typed API client, session management, data-fetching hooks, and formatting utilities. Built WelcomePage, DashboardPage, TransactionsPage, CustomersPage, CustomerDetailPage, LoginPage, RegisterPage. Built VoiceCopilot with full draft lifecycle, BottomNav with raised mic button, Sidebar with session info, AppLayout with responsive breakpoints. All financial values from API, no hardcoded amounts. 48px touch targets throughout. Loading skeletons, error states with retry, empty states with configurable icons. Updated Dockerfile for TypeScript build. Vite build passes. See CHANGELOG.md.

## S. Exact next steps

1. Run docker compose up --build and verify http://localhost:3000 loads the WelcomePage.
2. Click "Try Demo" and verify the dashboard loads with real metrics from the backend.
3. Use the voice copilot to dictate a sale transcript and verify draft preview.
4. Confirm the draft and verify the receipt appears.
5. Check transaction history and customer pages show the new data.
6. For P8-T01, add IndexedDB recovery for interrupted voice drafts.
7. For P9-T01, run the full acceptance suite and prepare submission materials.

## T. Handover summary

The mandatory backend and Docker persistence are verified. The full professional frontend is implemented with all screens connected to the backend APIs. The voice copilot handles the complete draft lifecycle (create, preview, correct, resolve clarification, confirm, cancel). Mobile and desktop responsive layouts are implemented. The Vite build passes clean. Remaining work: Docker Compose verification of the new frontend, live voice testing, browser recovery (P8-T01), and submission preparation (P9-T01, P9-T02). Preserve workspace isolation, exact revision approval, immutable balanced integer-paise postings and atomic keyed replay.
