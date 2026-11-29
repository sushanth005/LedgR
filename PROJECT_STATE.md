# LedgR project state

## A. Project overview

Voice-first bookkeeping for Indian micro-businesses, starting with Telugu-speaking kirana, hardware and repair merchants. Theme is Livelihoods and Small Business. Submission deadline in the requirements is 30 November 2026, 11:59 PM IST. Round 2 targets live dictation, draft correction and confirmation, integer-paise accounting, customer credit and repayments, persistent reports and keyless Docker on port 3000. Native Android, advanced offline recognition and cloud sync are finale scope.

## B. Current development snapshot

Updated 29 November 2026, 20:36 IST. Phase 0 planning and Phase 1 scaffold verification complete. Next task is P1-T03, storage, authentication and demo workspace. Workspace has no Git metadata, branch, commit or tracked working-tree status. P0 business features and submission packages are pending.

## C. Current technology stack

Bootstrap uses React, TypeScript and Vite, Python/FastAPI and Nginx via Compose. SQLAlchemy, Alembic and SQLite persistence are planned. No parser, auth, speech or provider SDK is installed as part of the scaffold. Dependency versions are specified in component manifests. See docs/ARCHITECTURE.md.

## D. Repository structure

| Path | Purpose and status |
|---|---|
| docs/PRODUCT_REQUIREMENTS.md | Original requirements, preserved |
| AGENTS.md, IMPLEMENTATION_PLAN.md, PROJECT_STATE.md, CHANGELOG.md | Permanent instructions, roadmap, handover and history |
| docs/ARCHITECTURE.md, docs/DATABASE_SCHEMA.md, docs/API_REFERENCE.md | Target contracts and current implementation markers |
| frontend/ | Static foundation shell, React entry and Nginx proxy configuration |
| backend/ | FastAPI process with health route, no domain services |
| docker-compose.yml, .env.example, .gitignore, README.md | Compose topology, environment defaults, ignore rules and baseline use |

## E. Feature status

| Feature | Status | Paths and verification |
|---|---|---|
| Planning and repository layout | TESTED | Required documents, source inventory and Compose configuration checked |
| Docker runtime, frontend assets and health | TESTED | Keyless Compose build, asset delivery and health over HTTP; browser UI testing pending |
| Authentication, demo, database | NOT_STARTED | backend/app, backend/migrations |
| Accounting, reports and credit | NOT_STARTED | backend/app/services/accounting |
| Wispr Flow, parser, drafts and confirmation | NOT_STARTED | frontend/src, backend/app |
| Recovery and release | NOT_STARTED | P8-T01 and P9 in plan |
| Simulated reconciliation and other P1 | DEFERRED | No simulated integration is running |
| Native Android integration, advanced ASR and cloud sync | DEFERRED | Finale P10-T01 |

## F. Architecture and data flow

The scaffold routes /api through Nginx to FastAPI. Planned session resolution scopes the transcript, draft, approval, accounting commit and read queries to one business. Offline draft recovery, external voice and sync designs are in docs/ARCHITECTURE.md.

## G. Database state

Compose reserves ledgr_data mounted at /data and passes the future database path. There is no database initialization, migration, seed or demo workspace. Initial tables, constraints, postings and backup approach are specified in docs/DATABASE_SCHEMA.md.

## H. API implementation status

GET /api/health is public, takes no input and returns status ok from backend/app/main.py. It currently verifies process reachability. HTTP verification through the frontend passed. All /api/v1 contracts are proposals.

## I. Frontend implementation status

Only the root scaffold is present. Application navigation, accessibility checks, responsive workflow, localization, data binding and voice components belong to subsequent tasks.

## J. Wispr Flow and external dependencies

Official docs describe external dictation into focused fields on desktop and an Android Flow Bubble. Planned demo uses Windows or Mac and user-driven activation. Browser activation and recording status are outside this design. Real dictation is untested. Manual typing/paste and labelled samples are planned fallbacks. No simulated integrations or optional AI are currently implemented. [Wispr Flow documentation](https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation)

## K. Configuration and environment

Host tools observed were Node 22.20.0, npm 10.9.3, Python 3.14.0 and Docker Compose 5.2.0. Container versions are in Dockerfiles. LEDGR_DB_PATH defaults to /data/ledgr.sqlite3 for the upcoming storage task. No credentials or .env required by design. Use the root Compose commands in README.md. No automated app test command exists yet.

## L. Completed tasks

P0-T01, P1-T01 and P1-T02 completed 29 November 2026. Reviewed all 33 requirements sections, captured the architecture and contracts, created the source/config layout and verified both Compose services. See testing below and the changelog for command evidence.

## M. Work in progress

P1-T03 is next and has not started. No domain implementation is partially written. The scaffold is running on localhost:3000.

## N. Pending tasks

Begin with migration/readiness and scoped demo/auth in P1-T03. Start the independent P3-T01 real-device check early. The plan records the ordered backlog, dependencies, target files and acceptance checks.

## O. Known bugs and blockers

- LEDGR-001, resolved for this session. Sandboxed docker info returned permission denied on the Docker Desktop Linux engine pipe, and a sandboxed HTTP request could not connect to the mapped port. Both checks passed with approved host access. Keep using an environment with Docker daemon and localhost access for runtime tests.
- LEDGR-002, source control unavailable. git rev-parse reports this is outside a Git repository. Confirm intended checkout or initialize Git and publish from an authorized account during submission. Planning can proceed.

## P. Testing and verification

- PASS — inspected all requirements, checked initial file inventory and validated Compose configuration with docker compose config --quiet.
- PASS — Node parsed package.json and Python parsed backend/app/main.py. The requirements SHA-256 matched the initial read.
- PASS — Docker Engine 29.6.1 / Compose 5.2.0. docker compose up --build --detach --wait built both services and created the named volume. HTTP checks without .env returned 200 for the shell and JS bundle, and health returned status ok through Nginx.
- PASS — docker compose down then docker compose up --detach --wait recreated the services. curl.exe returned {"status":"ok"} afterward. The volume was retained.
- NOT_RUN — browser rendering, database persistence, app unit/integration/E2E, live voice and security tests. Record future results in docs/TEST_REPORT.md.

## Q. Architectural decisions

- ADR-001. SQLite and a named volume minimize setup versus a separate database service. Use one writer service and explicit migrations so later PostgreSQL evaluation has a clear boundary.
- ADR-002. Responsive browser delivery and focused external dictation keep Android tooling out of Compose. Native wrappers require separate verification. Device and provider availability remain independent of the web app.
- ADR-003. Integer paise and balanced immutable postings support reproducible balances and audit. A deterministic parser proposes drafts, with ambiguity routed to clarification. This trades open-ended language coverage for verifiable financial safety.

## R. Latest changes

Added the seven planning documents and Compose/frontend/backend scaffold. No requirements edits, removals, database schema application, business API, development bug fix or delivered accounting behaviour. See CHANGELOG.md.

## S. Exact next steps

1. Read docs/DATABASE_SCHEMA.md, docs/API_REFERENCE.md and backend/app/main.py. Confirm the baseline with docker compose up --build --detach --wait and GET /api/health on localhost:3000.
2. Start P1-T03 in the plan and implement backend/app/database.py and the first Alembic revision under backend/migrations. Configure foreign keys and write-lock acquisition, run migrations in container startup, and extend health to check schema and storage readiness.
3. Add scoped registration, sessions and demo creation in backend/app/security and backend/app/api. Add tests in backend/tests and run them with pytest. Exercise first and repeated migration, restart persistence, demo isolation, unauthorized access and logout. Expect readiness only with a usable schema, persisted demo customers and rejection of cross-workspace IDs.
4. Record actual results in the state files and test report. Start P2-T01 after storage and isolation pass.

## T. Handover summary

Planning and the keyless HTTP scaffold are verified. Browser rendering, storage, business features and live dictation are pending. No remaining scaffold blocker was observed with host access. Implement P1-T03 next and preserve server-scoped exact-revision approval, integer paise and atomic ledger writes.
