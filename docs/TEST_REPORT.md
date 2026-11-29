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

## Phase 4 integrated acceptance

Ran 29 November 2026 on Windows with Playwright 1.56.0, headless Microsoft Edge, and Docker Compose. Used an isolated project named ledgr-phase4-e2e on port 3031 with its own SQLite volume. The regular site and ledger on port 3000 were left intact.

| ID | Checks | Actual result | Status |
|---|---|---|---|
| E2E-01 | 1–3. Focused transcript insertion, locale extraction and split paise | The editable control accepted inserted Telugu/English text and waited for submit. Split sale preview had 50000 total, 20000 cash, 20000 UPI and 10000 credit. Hindi numeric repayment and Telugu product fixtures parsed correctly. This exercised the browser text boundary. | PASS |
| E2E-02 | 4–6. Corrections, clarification and approval | Cash corrections moved the draft through revisions 1, 2 and 3 and credit through 10000, 5000 and 10000 paise. Stale approval returned 409. Hindi repayment required a payment method and disabled confirmation before clarification. Separate explicit transcript and button approvals succeeded. A cancelled draft left no posted receipt. | PASS |
| E2E-03 | 7–8. Atomicity and duplicate prevention | File-backed tests injected a late write failure and verified rollback of postings, payment, audit, product annotation and draft transition. Browser fault injection forwarded the approval to the backend, then lost the committed response. Replay after reload used the identical key and body, returned 200 and left exactly one sale. | PASS |
| E2E-04 | 9–12. Customer, dashboard, partial repayment and queries | Customer detail updated from ₹100 to ₹50 and the dashboard refreshed. Final figures were ₹500 sales, ₹250 cash, ₹200 recorded and pending UPI, and ₹50 outstanding. Sales and customer credit queries returned matching figures. The product price candidate button resolved the selected record without posting. | PASS |
| E2E-05 | 13. TTS handling | Test speech API received the backend text and Telugu locale, an empty voice list produced a visible fallback with no speech request, and a matching test voice could replay the answer. Mute suppressed replay. | PASS |
| E2E-06 | 14. Error handling | Baseline browser run reproduced transcript loss after an aborted request. Patched run retained the transcript, disabled confirmation offline, recovered a failed draft restore and refreshed the latest revision after a stale approval. A failed approval response never marked the transaction as saved before verified replay. | PASS |
| E2E-07 | 15–16. Persistence and keyless Docker | Fresh isolated volume started from Compose without a .env or API keys. The two authorized receipts and dashboard totals survived container recreation on both desktop and mobile-sized runs. | PASS |
| E2E-08 | Backend suite and frontend compilation | `python -m unittest discover -s tests -v` passed 22 tests. `tsc --noEmit` returned zero errors. Docker built the production Vite bundle with its chunk-size warning. | PASS |
| E2E-09 | 1, 13. Live Wispr Flow and audible TTS | A Windows Start-menu registration was found. Live microphone capture, Wispr insertion and audible regional speech were outside headless verification. | NOT_RUN |

### Reproduce the browser suite

Install `tests/requirements-e2e.txt` in a test virtual environment. With Playwright Chromium installed, run `python tests/voice_e2e.py --url http://127.0.0.1:3000` from the repo root. Use `--channel msedge` for installed Edge. The suite creates fresh demo workspaces with synthetic records.

For container-recreation verification on Windows, start the separate project using this PowerShell command. Its volume is independent of the regular site.

```powershell
$ledgrE2EOverride = @'
services:
  frontend:
    ports: !override
      - "127.0.0.1:3031:80"
'@
$ledgrE2EOverride | docker compose -p ledgr-phase4-e2e -f docker-compose.yml -f - up --build --detach --wait
python tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge --restart
```

### Manual acceptance still required

1. On Windows or macOS, launch and sign in to Wispr Flow, grant microphone access and open a fresh LedgR demo. Select **Focus & Dictate**, use the configured Wispr shortcut and record whether finalized text lands in the same field without creating a draft until submitted. [Wispr Flow first dictation](https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation)
2. Dictate the mixed split-sale fixture, two corrections, an explicit approval and the Hindi ₹50 repayment. Also try Telugu and English separately, one uncertain amount and a noisy or interrupted utterance. Record actual inserted text and whether the preview clarifies uncertainty. Verify ₹500 sales, ₹250 cash, ₹200 pending UPI and ₹50 outstanding.
3. With installed Telugu and Hindi voices, listen to the review and query responses. Verify the intended locale, mute and replay by ear. Try a missing voice and confirm the visual answer remains available. Record the OS, browser, Wispr version, voice used, phrase and actual outcome. Use physical Android or iOS if making a platform-specific dictation claim.

Phase 4 stays open until the live checks are recorded.
