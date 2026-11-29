# LedgR project state

## A. Project overview

LedgR provides voice-first bookkeeping for Indian micro-businesses, initially Telugu-speaking kirana, hardware and repair shops. The theme is Livelihoods and Small Business. The requirements record the submission deadline as 30 November 2026, 11:59 PM IST. Round 2 prioritises dictation into a draft, correction and explicit confirmation, split payments, customer credit and repayments, persistent reporting and keyless Compose on port 3000.

## B. Current development snapshot

Verified 29 November 2026, 20:53 IST. Mandatory backend implementation and integration smoke completed. Next is P3-T01, the editable dictation field and live device verification. Checkout is main at 399c461 before the current uncommitted backend and documentation changes. Submission and frontend workflow are pending.

## C. Current technology stack

Python 3.13 in Docker, FastAPI, Pydantic, SQLAlchemy Core 2.0.45, Alembic 1.17.2, SQLite and tzdata. Standard-library scrypt and hashed opaque sessions handle identity. React/Vite and Nginx still serve the existing frontend scaffold. Backend transcript parsing uses deterministic rules and confirmed workspace aliases. No AI or speech provider dependency ships in the backend.

## D. Repository structure

| Path | Purpose |
|---|---|
| backend/app/main.py, database.py, schema.py | App composition, readiness, engine, migration entry point and revision 0001 schema |
| backend/app/auth.py, common.py, customer_api.py | Scoped sessions, demo seeds, customer records and explicit alias confirmation |
| backend/app/accounting.py, draft_api.py | Journal rules, receipt assembly, revision-bound approval, atomic posting and replay |
| backend/app/parser.py, reports.py | Transcript interpretation, clarification and IST report queries |
| backend/migrations/, backend/tests/ | Initial revision, file-backed tests and API integration cases |
| frontend/, docker-compose.yml | Frontend scaffold, private backend, localhost port 3000 and named SQLite mount |
| docs/ | Product requirements, architecture, implemented schema and API contracts, test report |

## E. Feature implementation status

| Feature | Status | Evidence |
|---|---|---|
| Keyless Docker and persistent SQLite | TESTED | Recreated containers and verified the same session and posted totals |
| Authentication, demo isolation, customers and aliases | TESTED | Startup, login/logout, concurrent demo creation and cross-workspace access tests |
| Accounting, repayments, drafts and idempotency | TESTED | Split-payment, stale approval, replay, concurrency, overpayment, rollback and audit tests |
| Multilingual transcript parser and corrections | TESTED | Telugu, Hindi, English and code-switched fixtures |
| Dashboard and history APIs | TESTED | IST date boundaries, paging and revenue unaffected by repayments |
| Frontend screens, live Wispr Flow and recovery | NOT_STARTED | Root scaffold only |
| Inventory, reversals, SMS reconciliation, advanced reporting | DEFERRED | See roadmap |
| Native Android, advanced offline recognition and cloud sync | DEFERRED | Finale |

## F. Architecture and data flow

Nginx proxies same-origin API requests to FastAPI. Opaque cookie sessions resolve a business. A transcript generates a scoped draft or read-only result. Corrections advance the revision and change the preview. Confirmation checks the revision, explicit approval, idempotency key and available receivables inside a SQLite write transaction. Reports read immutable postings. Browser recovery and external dictation are planned. See docs/ARCHITECTURE.md.

## G. Database state

Alembic revision 0001 applies at app startup. SQLite uses WAL, foreign keys and a five-second busy timeout. Compose mounts ledgr_data at /data and uses /data/ledgr.sqlite3. Demo workspaces start with three synthetic customers, confirmed Ramesh aliases and zero prior sales. No seed financial postings are created. Journal, transaction, payment, audit and idempotency rows are immutable. See docs/DATABASE_SCHEMA.md.

## H. API implementation status

Public health and auth routes, cookie-scoped customer and alias routes, draft creation/read/turn/confirm/cancel, transaction history and dashboard are implemented. Swagger at /api/docs and OpenAPI at /api/openapi.json. docs/API_REFERENCE.md records request and response details. No payment settlement verification is exposed.

## I. Frontend implementation status

The React root renders the LedgR scaffold. No application screens, voice widget, localized labels, review UI or frontend API calls exist yet.

## J. Wispr Flow and external dependencies

Vendor docs support insertion into a focused field. The frontend phase will test the user-driven flow on a supported desktop device with client sign-in and microphone access. Backend transcript fixtures are typed text. Live dictation and device TTS are untested. [Wispr Flow first dictation](https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation)

## K. Configuration and environment

Compose starts with docker compose up --build and no .env. LEDGR_DB_PATH defaults to /data/ledgr.sqlite3 in Compose and backend/data/ledgr.sqlite3 when run directly. Install backend/requirements-test.txt in a virtual environment and run python -m unittest discover -s tests -v from backend. Use docker compose logs backend for startup diagnostics.

## L. Completed tasks

- P0-T01, P1-T01 and P1-T02 established planning, scaffold and Compose.
- P1-T03 delivered storage, registration, login/logout, isolated demos, customer APIs and confirmed aliases.
- P2-T01 delivered balanced sale, repayment and expense postings, audit and atomic receipt persistence.
- P4-T01 and P4-T02 delivered transcript interpretation, persisted drafts, revision checks and idempotent confirmation.
- P7-T01A delivered backend dashboard and scoped history APIs.

## M. Work in progress

No partial backend change remains. Docker services are running locally after smoke recreation. A synthetic demo was used to test persistence. P3-T01 is the next unstarted task.

## N. Pending tasks

P3-T01 focused dictation and real-device verification, P5-T01 voice preview and confirmation UI, P7-T01 dashboard and customer screens, P8-T01 browser recovery, then P9-T01 and P9-T02 release checks and submission. See plan for dependencies and verification.

## O. Known bugs and blockers

- LEDGR-001. A sandboxed docker info call returned access denied on the Docker Desktop engine pipe. Approved host access allowed the Compose build and persistence smoke to pass. Use a host with daemon and loopback access.
- LEDGR-002. Previous missing Git metadata is resolved. The workspace has a valid main checkout.
- LEDGR-003. The parser handles the documented fixture vocabulary and amounts written with digits. Unparseable initial amounts require a new draft. Actual transcription quality awaits a supported device. Prototype localhost auth has no deployment rate limiting.

## P. Testing and verification

PASS. Thirteen automated unittest cases for file-backed storage, authentication, aliases, journal rules, transcript fixtures, explicit approval, isolation, rollback, concurrency and reporting. PASS. Compose config, keyless build, readiness, synthetic sale and repayment, replay and persisted totals after container recreation. NOT_RUN. Live dictation, browser workflow and optional integrations. See docs/TEST_REPORT.md.

## Q. Architectural decisions

- SQLite with Alembic and a named Docker volume avoids a database service while retaining explicit upgrade boundaries.
- Use integer paise, immutable balanced journals and a write lock. Reports calculate balances from ledger rows.
- Use salted scrypt from the standard library and random session token digests. Basic localhost authentication stays independent of configured secrets.
- Use deterministic transcript interpretation. Preserve pending UPI records separately from settlement. Keep native tooling outside the web runtime.

## R. Latest changes

Added backend schema and migration, auth and customer APIs, accounting, draft and report modules, tests, Docker migration packaging and documentation. Fixed sentence-final punctuation in monetary corrections, retained amount clarification through customer selection and kept negated repayment methods unresolved. The rebuilt image passed readiness and the negation regression check. See CHANGELOG.md.

## S. Exact next steps

1. Read docs/API_REFERENCE.md and inspect frontend/src/main.tsx.
2. Run docker compose up --build and verify http://localhost:3000/api/health returns status ok. Use a clean demo session when reproducing the API walkthrough.
3. For P3-T01, build a focused editable transcript input in frontend/src/features/voice. Accept plain text, supply a Wispr Flow activation hint and label manual input. Advance the task after live insertion on a supported device and record OS, browser and phrase tested.
4. In P5-T01, send transcripts to /api/v1/drafts and show the returned revision and preview before enabling explicit approval. Wire cancellation, correction and a single idempotency key per approval attempt. Verify that stale revisions and failed requests never render as saved.
5. Continue with P7-T01 after the full frontend approval flow succeeds.

## T. Handover summary

The mandatory backend and Docker persistence are verified. The frontend still needs the merchant workflow and live voice testing. Preserve workspace isolation, exact revision approval, immutable balanced integer-paise postings and atomic keyed replay.
