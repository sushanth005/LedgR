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

## P4-T05 spoken amounts

Ran 29 November 2026 on Windows. `python -m unittest discover -s tests -v` passed 36 backend tests, including 14 spoken-number test cases. `tsc --noEmit` passed. The keyless isolated Docker build and `python tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge` passed at 1280×800 and 390×844. Browser tests submitted the original words through the widget and verified both the API data and visible numbers.

| Fixture | Actual result |
|---|---|
| Two hundred shopping చేశాడు. Hundred cash ఇచ్చాడు. Hundred UPI చేశాడు. | Ready sale, ₹200 total, ₹100 cash, ₹100 UPI and ₹0 credit. No posting before approval. |
| రమేష్ bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్. | Ready sale with ₹500 total and ₹100 remaining credit for Ramesh. |
| సురేష్ వెయ్యి రూపాయలు cash ఇచ్చాడు. | ₹1,000 cash sale matched to Suresh in a new demo. |
| Ramesh bill five hundred rupees. | ₹500 total, payment-method clarification and a rejected approval attempt. |
| दो सौ cash और तीन सौ UPI. | ₹200 cash, ₹300 UPI and a disclosed derived total of ₹500. |
| Cash three hundred కాదు, two hundred. | Cash changed to ₹200 on the next revision. UPI stayed ₹200 and remaining credit recalculated to ₹100. |
| పావు కిలో sugar అమ్మాను. | Sugar at 250 g with a missing-amount clarification. |
| రమేష్ old balance లో hundred cash ఇచ్చాడు. | ₹100 cash repayment against existing credit. Revenue stayed at ₹200 in the seeded test. |
| Sugar price hundred rupees ఆ? | Read-only catalog inquiry and zero transaction records. |
| Fifteen hundred bill, five hundred cash, remaining credit. | ₹1,500 total, ₹500 cash, ₹1,000 credit and a missing-customer clarification. |

Additional cases covered decimal words, Indian grouping, Telugu and Devanagari digits, mixed scales, Romanised numerals, quantity fractions, dates, identifiers, negation, bargaining, and conflicting amounts. The first normalisation run found Hindi fractional scales rendered an integral value as `150.0`. Fixed the canonical output and reran the suite. Transcript fixtures verify the application text boundary. They do not provide new microphone, Wispr recognition or audible TTS evidence.

## P4-T06 billed-and-paid voice phrasing

The targeted mixed-language regression reproduced HTTP 200 with `intent: unsupported` before the fix. After recognizing “billed” and “in cash”, all 37 backend tests passed. The regression verified ₹500 total, ₹200 cash and ₹300 credit, and verified that an unmatched customer blocks approval without hiding the amounts.

Rebuilt the isolated Compose project on port 3031 and reran the voice browser suite in Edge at 1280×800 and 390×844. Both runs showed the expected sale preview and retained the explicit approval requirement.

## P4-T07 new customers in voice bills

All 39 backend tests passed. Added tests for Telugu name suggestion, spoken name follow-up, exact alias reuse, stale revision rejection, separate bill approval, and reuse of the created customer in a later bill. TypeScript checking passed. Rebuilt the isolated Compose stack and passed Edge at 1280×800 and 390×844 with the suggested editable name and Add customer to draft action.

## P4-T08 anonymous walk-in billing

All 40 backend tests passed. Posted unnamed cash and UPI sales with null customer IDs and an unchanged customer count, including generic labels and “customer was billed”. An anonymous credit sale still required a customer. Edge passed at 1280×800 and 390×844 with a walk-in preview, no add-customer action and enabled bill confirmation.

## P5-T02 assistant

41 backend tests passed. The assistant reported posted UPI separately from pending verification and answered Hindi total expenses from the ledger. Edge desktop and mobile runs against rebuilt Compose verified UPI and expense answers.

## P5-T03 reversal

43 backend tests passed, including double-entry compensation, exact replay, duplicate refusal and settled-credit protection. TypeScript and the two Edge viewports passed for selecting a repayment, previewing the impact, confirming and seeing outstanding credit refresh.

## P5-T04 simulated SMS

44 backend tests passed, including ambiguous matches, duplicate references and payment reuse refusal. TypeScript and both Edge viewports passed the synthetic inbox flow without changing UPI bank status.

## P5-T05 inventory

45 backend tests passed, including half-kilo intake, quarter-kilo sale, stock replay, atomic oversell rejection and reversal stock restoration. TypeScript and both Edge viewports passed voice adjustment review, approval and low-stock results.

## P5-T06 reminders

46 backend tests passed. Partial repayment changed the balance used for the reminder, a zero balance produced no share text, and no financial write occurred. TypeScript and Edge desktop/mobile validated customer selection, the rendered message, and the encoded WhatsApp link. No WhatsApp message was sent.

## P5-T07 offline recovery

47 backend tests and TypeScript passed. The isolated Edge suite passed at 1280×800 and 390×844 with container recreation, lost confirmation response replay, offline controls, and a forced IndexedDB failure followed by recovery of unsent text from the newer local-storage snapshot.

## P5-T08 multilingual controls and final Phase 5 regression

On 30 November 2026, the backend suite passed 49 tests. It covered Romanised queries against posted amounts, negative net sales after a later-day reversal, cross-workspace isolation and the SMS time window. TypeScript and Compose config validation passed. The final isolated Compose build started with no .env or API keys.

The full Edge suite ran at 1280×800 and 390×844 with `--restart`. Both runs passed the existing voice transaction, reversal, inventory, simulated inbox, reminder and offline paths plus actual rendering of Hindi and Telugu controls. The suite verified the WhatsApp preview link without opening it or sending a message. Physical Wispr Flow microphone capture and audible device TTS remain manual checks.

## 2026-11-30 — Submission audit regression

| Check | Observed result |
| --- | --- |
| Backend `python -m unittest discover -s tests` | 49 passed after the initial parser changes. The first expanded run exposed an order-dependent inventory assertion in the test. After selecting Sugar by name and adding export coverage, the final suite passed 55 tests. |
| Frontend `node_modules/.bin/tsc --noEmit` | Passed after the frontend changes. |
| `docker compose config --quiet` and `docker compose up --build --detach --wait` | Passed. The standard listener at 127.0.0.1:3000 returned `{"status":"ok"}` through Nginx. No .env was present and Compose requires no provider keys. The Vite production build passed with a bundle-size warning. |
| `python tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge --restart` | Passed at 1280×800 and 390×844 after the final app build. The main flow verified multilingual input, preview and correction, explicit approval, replay without duplicate sales, repayment, dashboard refresh, reversals, synthetic SMS, inventory, reminder preview, browser recovery and persisted receipts after isolated container recreation. The final mobile submission smoke passed sample setup, profile edit, scoped JSON download, receipt reversal with impact preview, INR-to-paise inventory pricing, unnamed repayment customer selection and confirmed demo reset. |
| Reverse proxy | TestClient verified an explicitly configured HTTPS origin, issuance of a Secure cookie and refusal of a foreign origin. A live TLS terminator was not exercised. |
| Pitch draft | Six pages, 10,582 bytes. Text extraction and page rendering succeeded. |

The browser tests insert transcript text into the focused field and use a synthetic speech-voice fixture. Live Wispr Flow microphone capture and audible Telugu and Hindi device playback remain **NOT_RUN**. No real bank SMS, independent bank settlement, WhatsApp delivery, submission video or repository publication was exercised. The test Compose project uses a separate volume. The normal localhost instance and its existing volume remain running.

P1-08 remaining under the feature freeze: transaction free-text search, dashboard date presets and expanded charts/lists, and CSV export. Browser draft recovery does not provide a cached offline app shell.

## 2026-11-30 — Comprehensive product-audit scenarios

Run the backend from backend with `python -m unittest discover -s tests`. Run Edge from the repository root with `py -3.14 tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge --restart` and `py -3.14 tests/product_audit.py --output output/audit/final`. The Playwright path in this workspace is `.venv/playwright`, and its greenlet wheel requires Python 3.14. The isolated Compose project is `ledgr-phase4-e2e` with frontend port overridden to 3031.

| ID | Expected | Actual and evidence | Result |
| --- | --- | --- | --- |
| 01 | Mixed Telugu/English bill resolves to Ramesh with ₹500 total and ₹200/₹200/₹100 split | Exact transcript passed in test_submission_audit.py. Microphone input not exercised. | PASS (transcript) |
| 02 | Cash changes to ₹250, credit to ₹50, UPI stays ₹200 | Exact transcript and new revision verified; stale approval regression remains covered. | PASS |
| 03 | “సరే, save చెయ్యి.” approves one exact revision and updates ledger | Exact phrase posted once in the API regression. Edge replay and persistence suite verifies the browser path. Actual audio not exercised. | PASS (transcript) |
| 04 | ₹20 repayment leaves ₹30 outstanding; revenue stays ₹500 | Exact transcript passed in test_submission_audit.py after the corrected sale. Baseline ₹50 repayment scenario also verifies ₹500 revenue, ₹250 cash, ₹200 UPI and ₹50 outstanding. | PASS |
| 05 | Today’s sales from records with visible response | API and browser query covered, with a mocked TTS bridge. | PASS |
| 06 | Quarter-kilo sugar matches 250 g and insufficient amount requests clarification | test_voice.py and test_spoken_amounts.py. Stock is changed in the approved path only. | PASS |
| 07 | Duplicate signed-in customer names require selection | test_backend.py ambiguity and no commit before selection. | PASS |
| 08 | Price inquiry is read-only | test_submission_audit.py and test_spoken_amounts.py. | PASS |
| 09 | Synthetic SMS matches one UPI payment and is not reused | test_phase5.py and browser fixture. No real settlement. | PASS (simulation) |
| 10 | Reversal uses explicit review and compensating entries | test_phase5.py and browser reversal paths. | PASS |
| 11 | Outstanding-balance reminder is editable before external handoff | Editable text and share URL inspected in Edge. No real delivery exercised. | PASS (local share flow) |
| 12 | EN/TE/HI core interface changes and persists | Both Edge viewports captured localized core dashboard and copilot. Full copy coverage remains partial. | PASS (core) |
| 13 | Prepayment posts to separate advance liability | Liability workflow is absent. test_submission_audit.py verifies a read-only unavailable response so advances cannot be mistaken for sales or repayments. | BLOCKED |
| 14 | Recover draft after offline interruption and avoid duplicate posting | Browser network-loss and IndexedDB fallback tests. Offline shell launch is outside coverage. | PASS |
| 15 | Isolated container recreation preserves receipts and dashboard | Browser `--restart` test and standard port 3000 health. | PASS |
| DEVICE | Live Wispr Flow, room noise/accent, audible regional TTS and Android accessibility | Follow docs/DEMO_SCRIPT.md on a signed-in supported device with installed voices. Browser tests insert text and mock synthesis. | NOT_RUN |

Backend result: 58 passed. TypeScript `node_modules/.bin/tsc --noEmit` passed. Docker Desktop initially had no running daemon and the browser stack was unavailable. Starting Docker Desktop restored the isolated and regular stacks. The visual suite captured 32 views. Two intermediate reminder locators failed because the editable field was nested in a label containing its value. The final implementation uses an explicitly associated accessible label.

### Performance observations

A single local, warm measurement through Nginx returned root in 1.96 ms (1.89 ms TTFB) and health in 3.50 ms. This neither measures browser rendering nor predicts Android network performance. The built JS is 749,757 bytes uncompressed and CSS is 43,339 bytes. Vite emits the bundle-size warning. One Docker stats snapshot showed backend 56.27 MiB and frontend 18.37 MiB. No throttled-device, concurrent-load or database profiler run was completed.

Final Edge result: both desktop and Android-sized browser-to-ledger runs passed with `--restart`. The final mobile smoke also passed settings and persistence, synthetic demo reset, receipt reversal, price conversion, anonymous repayment selection and scoped export. A separate Edge bounds sweep passed at 320, 360, 375, 393, 412, 768, 1024, 1280, 1440 and 1920 px for the dashboard and floating voice panel. No physical Android keyboard or TalkBack was involved.

## Targeted feature completion

- `python -m unittest discover -s tests` in backend passed 59 tests. New integration coverage verifies alias conflict, retained receivable and transaction history after rename, and cross-workspace isolation for rename and regional inventory search.
- TypeScript initially caught an incomplete empty pagination fallback. After adding the nullable cursor, `tsc --noEmit` and `npm run build` passed. Vite retained its bundle-size warning.
- Both Compose builds started successfully. The visual script captured 32 screenshots across desktop and Android-sized widths in output/audit/feature-completion. An initial end-to-end run passed desktop and timed out on the mobile injected network-loss message. Final regression evidence follows below.

The subsequent Edge restart run passed at 1280×800 and 390×844. The mobile smoke verified the dashboard's recent and low-stock sections, customer rename and alias-based inventory search, plus the existing sale, repayment and recovery paths. The previous injected network-loss timeout did not recur.

After the final CSS change, refreshed all 32 Edge screenshots. Dashboard, Inventory and Customer Profile passed horizontal bounds at 320, 360, 375, 393, 412, 768, 1024, 1280, 1440 and 1920 px. The regular Docker stack was rebuilt and /api/health returned ok on port 3000. The viewport sweep did not emulate a physical Android keyboard.

## Final financial and full-stack regression

See REGRESSION_REPORT.md for commands, observed initial failures and successful reruns. Final result: 62 backend tests passed. TypeScript, Vite production build, Compose configuration and health, and both Edge viewports passed. The exact typed-transcript flow verified two balanced audited receipts and ₹30 credit remaining, with ₹500 revenue, ₹270 cash and ₹200 pending UPI. The browser test retries confirmation after a lost reply and verifies persistent receipts after container recreation. This test does not exercise microphone capture, audible regional TTS, bank settlement or WhatsApp delivery.

## Clean-source Docker release acceptance

See RELEASE_REPORT.md for the full command and result matrix. `docker compose config --quiet`, no-cache dependency build, plain Compose auto-build, API health, down/up with retained volume, 62 backend tests and TypeScript passed. Edge passed at 1280×800 and 390×844 against the isolated clean source. Route/language screenshots, synthetic login, exact multilingual ₹500 sale with pending UPI and ₹20 repayment also passed. Standard port 3000 rendered LedgR in both viewports. The isolated ₹50 test receipt and all compared export tables and metrics survived container replacement. Live Wispr microphone and audible regional speech remain NOT_RUN. No public candidate push or demo submission was performed.

## Render, Vercel and PostgreSQL preparation

| Check | Command or environment | Result |
| --- | --- | --- |
| Backend SQLite | `python -m unittest discover -s tests` from backend | PASS, 65 tests including deployment config and exact-origin preflight |
| Frontend | `tsc --noEmit` and `npm run build` from frontend | PASS, dist generated with existing bundle-size warning |
| Keyless local Compose | No .env, `docker compose config --quiet`, rebuilt stack and /api/health on 3000 | PASS |
| Local browser regression | `py -3.14 tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge --restart` against isolated SQLite Compose | PASS at 1280×800 and 390×844, including restart and exact multilingual accounting |
| PostgreSQL 17 | Disposable TLS-enabled Docker instance with a custom trusted test certificate, and Render-style API container with PORT=10000 | PASS, migrations and health, 25 billion paise sale, balanced postings, concurrent idempotent replay, tenant isolation, repayment and reversal guard, export, inventory and SMS candidates |
| TLS and database protection | pg_stat_ssl, attempted immutable record update on synthetic data, restart, then a connection using the system trust store against the untrusted fixture | PASS, TLS active, update rejected, records retained on restart, untrusted certificate rejected |
| Hosted provider verification | Neon, Render and Vercel accounts and actual deployed endpoints | NOT_RUN |

The local fixture used trusted certificate material specific to that fixture. Neon certificate verification and Vercel proxy/cookie behavior must be confirmed at the public URL. See DEPLOYMENT.md. The existing local Compose data was retained.
