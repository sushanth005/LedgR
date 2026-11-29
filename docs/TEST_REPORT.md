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
| VI-01 | P4-T03 | From backend run python -m unittest discover -s tests -v | 21 tests passed. Includes 0001 to 0002 migration with legacy draft approval, multilingual product and customer resolution, quantities, scope, cancellation, exact replay, rollback, malformed input and read-only queries. The initial run exposed “low in stock” falling through to generic inquiry. Fixed and reran. | PASS |
| VI-02 | P4-T03 | docker compose config --quiet, docker compose -p ledgr-phase4 build backend, and isolated docker run --rm smoke | Keyless readiness, product sale with localized draft text, exact approval replay and database-backed product rank passed. Running localhost stack was untouched. | PASS |
| VI-03 | P3-T01, P5-T01 | Supported-device voice and TTS playback | Transcript fixtures exercise received text. Live dictation, browser integration and playback need separate testing. | NOT_RUN |
