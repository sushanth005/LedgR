# Development changelog

Append significant changes in chronological order. Include task IDs, affected files, contract and dependency changes, tests, issues, breaking changes and follow-up.

## 2026-11-29 — P0-T01, P1-T01

Reviewed the requirements and created the seven planning and continuity documents. Added React/Vite and FastAPI bootstrap entry points, Nginx same-origin forwarding, Compose and environment defaults. Added a public process health route and scaffold dependency manifests. Verified inventory, source parse checks and Compose configuration. No migrations, financial endpoints, bug fixes or breaking changes.

## 2026-11-29 — P1-T02

Built and started both services with Docker Compose without a .env file or application credentials. Verified the HTML, JS bundle and proxied health response and repeated startup after compose down with existing images. Approved host access resolved an initial engine pipe and localhost access issue. Updated the plan and project state with results. Next is P1-T03 storage and identity.

## 2026-11-29 — P1-T03 and P2-T01 foundation

Added Alembic revision 0001, SQLite readiness, scoped cookie sessions and isolated demo customers. Added customer CRUD for creating and reading customers and confirming aliases. Added balanced sale, repayment and expense posting primitives. SQLAlchemy, Alembic and tzdata are pinned. Six unit and integration tests passed. Approval routes and transaction-level verification follow.

## 2026-11-29 — P1-T03, P2-T01, P4-T01, P4-T02, P7-T01A

Completed isolated customer and alias routes, deterministic multilingual interpretation, persisted revisions, explicit approval, cancellation, immutable journals, idempotent replay and database reports. The integration test caught sentence-final punctuation in amount corrections. Fixed it and added regression coverage for ambiguous edits and concurrent submissions. Thirteen backend tests passed. Added HTTPX for TestClient. The frontend remains on its existing scaffold.

## 2026-11-29 — Backend Compose verification

Packaged Alembic migrations in the backend image and excluded local data and caches from the Docker build context. Verified keyless startup, sale and repayment, replay and persistence after container recreation. Fixed negated repayment methods being interpreted as a payment method and verified the rebuilt image. Recorded evidence in docs/TEST_REPORT.md. Next is P3-T01 focused dictation.
