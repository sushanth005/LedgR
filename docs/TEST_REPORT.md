# Backend verification

Executed 29 November 2026 on Windows. Automated tests used host Python 3.14, file-backed temporary SQLite and FastAPI TestClient. Container smoke used Python 3.13 images and Docker Compose 5.2.0.

| ID | Task | Command or operation | Expected and actual | Result |
|---|---|---|---|---|
| BE-01 | P1-T03 | From backend run python -m unittest discover -s tests -v | Startup migrates empty DB and preserves session on reopen. Registration/login/logout, CSRF rejection, demo isolation and aliases behave as scoped. All cases passed. | PASS |
| BE-02 | P2-T01 | Same automated suite | Integer-paise postings balance. Invalid amounts fail. Forced idempotency-insert failure rolls back transaction, payments, ledger, audit and draft transition. Concurrent repayments cannot overpay. All cases passed. | PASS |
| BE-03 | P4-T01, P4-T02 | Same automated suite | Confirmed mixed-language sale, Hindi repayment, Telugu expense, clarification, stale revisions, non-posting inquiries, cancellation, duplicate replay and both successful and rejected contextual corrections. Initial run exposed sentence-final punctuation in an amount; fixed and reran. All cases passed. | PASS |
| BE-04 | P7-T01A | Same automated suite | Real aggregates exclude repayments from revenue, respect IST boundaries and preserve filtered history across restart. All cases passed. | PASS |
| BE-05 | P1-T02, P1-T03, P7-T01A | docker compose config --quiet; docker compose up --build --detach --wait; HTTP through Nginx; docker compose up --detach --wait --force-recreate | Build without .env or application credentials. Create isolated demo, post INR 500 split sale, replay approval, post INR 50 cash repayment, recreate containers and query dashboard with same session. Observed 50000 sales, 25000 cash, 20000 pending UPI and 5000 outstanding paise after recreation. | PASS |
| BE-06 | P3-T01, P5-T01 | Live device and browser testing | Live speech insertion, mobile review and TTS are pending. | NOT_RUN |

The Phase 2 automated run passed 13 tests. The rebuilt image also passed readiness and confirmed that a negated repayment method remains in clarification. The Docker smoke required approved host access after sandboxed engine access failed (LEDGR-001).

## Phase 4 verification

Executed 29 November 2026. Backend unittest on Windows used Python 3.14 with temporary file-backed SQLite databases. The isolated Docker smoke used the Python 3.13 backend image and an internal HTTP server with a temporary SQLite database.

| ID | Task | Command or operation | Actual result | Status |
|---|---|---|---|---|
| VI-01 | P4-T03 | From backend run python -m unittest discover -s tests -v | 21 tests passed (re-verified in 2.338s after Phase 4 frontend edits). Includes 0001 to 0002 migration with legacy draft approval, multilingual product and customer resolution, quantities, scope, cancellation, exact replay, rollback, malformed input and read-only queries. | PASS |
| VI-02 | P4-T03 | docker compose config --quiet, docker compose -p ledgr-phase4 build backend, and isolated docker run --rm smoke | Keyless readiness, product sale with localized draft text, exact approval replay and database-backed product rank passed. | PASS |
| FE-01 | P5-T01, P7-T01 | From frontend run `npx tsc --noEmit` and `npx vite build`; `docker compose up -d --build --wait` | Zero TypeScript errors; Vite production bundle built (`dist/assets/index-*.js` + `css`); both containers built and healthy on `http://localhost:3000` (`GET /api/health` -> `{"status":"ok"}`, `GET /` -> 200). | PASS |
| FE-02 | P5-T01, P7-T01 | Automated Chromium E2E on `http://localhost:3000` (`1280x800` and `390x844`) | Verified Welcome/Logout/Try Demo, movable & expandable semi-transparent Voice Copilot, Telugu/English split sale (`₹500`) + corrections (`Cash ₹250`, `Cash ₹250 కాదు, ₹200.`) + spoken confirmation (`Save చెయ్యి`), Telugu product sale (`Sugar • 250 g`) + cancel, Hindi repayment (`₹50`) + `Cash` clarification + button confirm, read-only queries (`Today sales ఎంత?`, `రమేష్ ఎంత ఇవ్వాలి?`), unfinished draft persistence across `page.reload()`, auto-refresh of Dashboard + Recharts + Transactions (`Cash`/`UPI`/`Credit`/`All` filters & receipt modal) + Customers (`Ramesh` `₹50`), and compact dialog fit on both `1280x800` and `390x844` after fixing header truncation and ResizeObserver clamping. | PASS |
| VI-03 | P3-T01, P8-T01 | Live Wispr Flow microphone dictation, audible `te-IN` TTS, and browser offline/disconnect fault injection | Headless browser verified visual TTS fallback notice (`"No te-IN speech voice available on this device; shown visually."`); live physical Wispr Flow app dictation, audible `te-IN` TTS playback, and offline network-drop replay simulation remain to be tested on a host device. | NOT_RUN |
