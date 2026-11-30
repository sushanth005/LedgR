# LedgR final financial and full-stack regression

30 November 2026. Baseline checkout was main at c7f586a. Verification used synthetic demo workspaces, temporary SQLite files and a separate Compose project and volume on port 3031. The normal application remains on port 3000. No merchant database was removed.

## Executed tests

| Check | Command or evidence | Status |
| --- | --- | --- |
| Backend baseline | From backend, `python -m unittest discover -s tests` | PASS, 59 tests |
| Simulated evidence regression before fix | `python -m unittest discover -s tests -p test_phase5.py` | FAIL. Non-UPI credit auto-matched and a missing reference was stored as NUMBER. |
| Final backend suite | `python -m unittest discover -s tests` | PASS, 62 tests |
| Frontend production and TypeScript | From frontend, `npm run build` and `node_modules/.bin/tsc --noEmit` | PASS. Existing Vite bundle-size warning. |
| Compose | `docker compose config --quiet`, `docker compose up --build --detach --wait` and localhost health | PASS. Both Compose projects healthy. |
| Browser initial run | `py -3.14 tests/voice_e2e.py --url http://127.0.0.1:3031 --channel msedge --restart` | FAIL on exit. Both main viewports and every exact-flow assertion passed. A Windows CP1252 success print failed when writing a rupee glyph. The print now uses ASCII. |
| Final browser rerun | Same Edge command after the test-only ASCII log correction | PASS at 1280×800 and 390×844, with the exact financial scenario, mobile feature smoke and persisted receipts after recreation. |
| Repository scan | Local reachable Git commits and the stored origin/main tracking ref. Filename scan and filename-only grep for common token and private-key formats. | PASS for checked patterns. No matching high-confidence credential pattern, private key or database filename. |
| Live Wispr Flow and audible regional TTS | Signed-in supported device and installed voices required | NOT_RUN |
| Real bank settlement and WhatsApp delivery | Simulation and share-preview paths only | NOT_RUN |
| Advances, contact validation and native offline ASR | Separate accounting model, persisted contacts and native ASR absent | BLOCKED |

## Financial integrity

- The mandatory ₹500 split and ₹50 cash repayment returned ₹500 revenue, ₹250 cash collected, ₹200 UPI and ₹50 outstanding. UPI remains pending independent verification.
- The exact multilingual sequence starts with ₹200 cash, ₹200 UPI and ₹100 credit. A spoken-word cash correction raises cash to ₹250 and lowers credit to ₹50. Explicit approval posts one sale. A ₹20 cash repayment yields ₹500 sales, ₹270 cash, ₹200 UPI and ₹30 outstanding. A sales query leaves the two committed receipts unchanged. Browser export assertions compare debit and credit totals per transaction and verify both audit events.
- Existing regression cases verify rollback after journal/audit insertion, concurrency under SQLite write locking, idempotent confirmation and reversal, cancellation and stale revision rejection, nonnegative receivables, reversal compensation, workspace isolation and preserved inventory on failed posting.
- Dashboard metrics come from backend ledger aggregation. Frontend use is limited to formatting, displaying returned values and updating the view after mutations.

## Multilingual and API findings

Tests cover English, Telugu, Hindi and Romanised/mixed transcripts, the exact ₹200 walk-in shopping transcript, non-transactional statements and seven regional quantity conversions. Telugu and Hindi reminder templates preserve the actual balance. External WhatsApp handoff offers an editable preview and explicit link. Stored customer phone number validation is absent.

A simulated SMS previously accepted a credit from a different payment rail if the amount and time matched. Regex backtracking also treated the text “reference number” as a reference. The fixed route requires an explicit UPI marker and a 5–40 character reference containing a digit. Rejection returns 422 without saving evidence. Valid matches remain simulated and do not change the UPI verification status. Duplicate references, candidate ambiguity and tenant scoping remain under coverage.

The restart test reopens a database and compares persisted exports, session language and an unfinished draft. It checks transactions, payments, ledger, audit, stock movement, customer and product aliases, and reconciliation evidence. Browser tests additionally recreate isolated containers and test dropped replies, logout-dependent auth in backend coverage, draft restore and stable retry keys. There is no cross-device queue or cached offline shell.

Changed production file: backend/app/reconciliation_api.py. Changed test files: backend/tests/test_phase5.py, backend/tests/test_submission_audit.py and tests/voice_e2e.py. No UI, ledger model, migration or dependency changes were required.

## Remaining release gates

Run docs/DEMO_SCRIPT.md on a supported device with a signed-in Wispr Flow installation. Focus the transcript field, dictate the exact bill, correction, approval, repayment and query above, then verify the extracted values and regional audio. Record device, browser, observed transcripts and audio outcomes in docs/TEST_REPORT.md. Continue clean-source Docker verification and repository/video publication separately. This audit covers reachable local history and does not certify the remote, production security or full original-product coverage. The configured GitHub page could not be fetched to verify public visibility.
