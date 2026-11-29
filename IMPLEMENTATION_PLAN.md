# Round 2 implementation plan

The flagship demonstration serves Indian micro-businesses, starting with Telugu-speaking kirana, hardware and repair merchants. A merchant dictates, reviews and corrects a split sale, explicitly confirms it, observes receivables and records a repayment. The prototype runs on Android-sized and desktop browsers against persistent data. The deadline recorded in the requirements is 30 November 2026, 11:59 PM IST.

## Delivery order

P0 is the release gate. Estimates are focused engineering time and exclude device setup, Docker downloads and submission production. Start the real-device dictation check alongside runtime setup. Keep the journal and draft service independent so parser work can start against fixtures while accounting tests run.

| ID | Priority | Dependencies | Effort | Status | Files, steps and acceptance / required verification |
|---|---|---|---|---|---|
| P0-T01 | P0 | None | Done | TESTED | Read all 33 sections, inspect the workspace, verify provider docs and review the seven documents for consistent contracts, priorities and handover. |
| P1-T01 | P0 | P0-T01 | Done | TESTED | Initialize frontend, backend and configuration directories with build entry points. Verify inventory and Compose configuration. |
| P1-T02 | P0 | P1-T01 | Done | TESTED | Built both images without .env or app credentials. Verified localhost:3000 HTML, JS asset and proxied health by HTTP. Compose created the named volume. Recreated containers using existing images and verified health again. |
| P1-T03 | P0 | P1-T02 | 3–4 h | NOT_STARTED | In backend/app/database.py and backend/migrations, implement the schema, migration runner, and startup readiness. In backend/app/security implement registration/session/demo scoping, secure hashes and cookies. Seed synthetic customers per demo. Verify first/repeated migrations, workspace isolation, logout, and concurrent demo creation. |
| P2-T01 | P0 | P1-T03 | 3–4 h | NOT_STARTED | In backend/app/services/accounting, implement sale, repayment and expense posting and grouped reports per schema. Test balanced paise, split sums, zero/negative/overflow, overpayment, concurrent repayments, atomic rollback and identical/mismatched idempotent retries. |
| P3-T01 | P0 | P1-T01 | 1–2 h | NOT_STARTED | In frontend/src/features/voice, focus a real editable input, document vendor shortcuts, accept paste or manual text, and use opt-in device TTS. Test live Wispr Flow insertion early on supported Windows or Mac. Capture locale/OS/browser and check unsupported/unavailable behaviour. Requires installed client, account, permissions and suitable device. |
| P4-T01 | P0 | P1-T03 | 3–4 h | NOT_STARTED | In backend/app/services/intelligence, normalise Telugu, Hindi, English and mixed text and amounts, resolve customer matches and distinguish sale, repayment, expense, query, bargain and price inquiry. Test duplicates, script and code-switch fixtures, ambiguous amounts and read-only classification. |
| P4-T02 | P0 | P2-T01, P4-T01 | 2–3 h | NOT_STARTED | Add persisted drafts and REST routes with revision checking, context corrections, cancellation, exact confirmation and atomic commit. Test stale confirmations, confirmation after cancellation, ambiguous corrections and lost responses. |
| P5-T01 | P0 | P3-T01, P4-T02 | 2–3 h | NOT_STARTED | Mount shared floating voice panel, accessible preview and receipt. Show clarification, pending UPI, saving and recovery states. Verify keyboard/touch flow and full live multilingual sale, correction, dictation approval and repayment. |
| P7-T01 | P0 | P2-T01, P5-T01 | 2–3 h | NOT_STARTED | Build dashboard, customer and transaction views with database aggregates. Route today's sales query through the same report. Test IST boundaries, real totals, no revenue from repayments, drill-through and empty states. |
| P8-T01 | P0 | P5-T01 | 1–2 h | NOT_STARTED | Persist unsubmitted text/draft references and in-flight confirmation request data in IndexedDB by workspace. Recover interrupted requests using the exact key and payload after checking session. Test disconnect, refresh and duplicate retries. |
| P9-T01 | P0 | P7-T01, P8-T01 | 2–3 h | NOT_STARTED | Add acceptance suite, smoke script, README, accounting/security/dependency/roadmap docs, test report and demo script. Test clean Compose startup, persistence across down/up, full multilingual walkthrough and cross-business isolation. |
| P9-T02 | P0 | P9-T01 | 2–3 h | NOT_STARTED | Prepare GitHub submission, ≤3-minute public/unlisted demo and selectable-text pitch PDF ≤30 pages and ≤10 MB. Verify organiser originality and AI rules and ≥300 meaningful original app lines. Cover market with sourced claims, risks and go-to-market. Publication depends on available accounts and authorization. |
| P6-T01 | P1 | P9-T01 | 3–4 h | DEFERRED | Simulated SMS evidence and matching; explicitly label the source, test duplicate refs, exact amount and time, ambiguity and mismatch. Core UPI remains pending until evidence exists. |
| P7-T02 | P1 | P9-T01 | 4–8 h | DEFERRED | Inventory, richer shop vocabulary, charts, assistant queries and reminders. Test regional units, explicit item confirmation, real report drill-down and user-controlled sharing. |
| P2-T02 | P1 | P9-T01 | 2–3 h | DEFERRED | Auditable reversals and confirmed demo reset. Test compensating postings, repeat reversal, over-reversal of receivables and refusal to reset merchant data. |
| P8-T02 | P1 | P9-T01 | 2–3 h | DEFERRED | Expand local recovery to an installable cached shell and managed queue. Test offline launch, expiry/logout and queued replay. |
| P10-T01 | P2 | Round 2 stable | Re-estimate | DEFERRED | Finale native Android packaging, system overlay, bank SMS access, verified offline multilingual ASR and authenticated cloud sync with conflict handling. Validate device permissions, on-device operation and replay/isolation. |

P0 estimates total roughly 22–33 focused hours before contingency. With around 27 hours of wall-clock time at planning, the upper range exceeds the deadline. Protect startup and the live voice-to-ledger path first. Delay polish, inventory, reminders, advanced widget positioning, simulated SMS, AI, advanced reporting, multi-branch and supplier tools. Track P1 separately. A typed sample can verify parser behaviour during provider trouble. Live dictation still requires evidence for the submission gate.

Unlisted task blockers are dependency gates in the table. Track environment failures in PROJECT_STATE.md. Section 26 of the requirements places simulated reconciliation, reversals, inventory and richer dashboards after the core slice despite references to them in earlier sections. Preserve pending UPI status and the ability to review and cancel unposted drafts in P0. Record which of the remaining requirements were deferred in the submission materials.

## Flagship acceptance fixture

With a synthetic Ramesh account and a known baseline, dictate “రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.” Change cash to ₹250 and check that residual credit becomes ₹50 and previous approval is stale. Dictate a second correction back to ₹200 to restore ₹100 credit. Say “Save చెయ్యి” and verify the revision-specific receipt and pending UPI badge. Record a ₹50 cash repayment. The changes from baseline must be ₹500 sales, ₹250 cash collected, ₹200 UPI recorded and pending, and ₹50 outstanding. Confirm the same values through the dashboard and a today's-sales query. Repeat on a clean workspace after restart. Include separate Telugu, Hindi and English speech cases and document what happened when noise or ambiguity affected dictation.

## Decisions and operating constraints

[Architecture](docs/ARCHITECTURE.md), [schema](docs/DATABASE_SCHEMA.md) and [API](docs/API_REFERENCE.md) specify the implementation contracts. Round 2 deploys through Compose on localhost. Optional public deployment requires TLS, hardened cookies, access controls and protection for merchant data. Browser-only recovery replays operations against the same local backend. Cloud synchronisation belongs to the finale.

Prioritise keyboard access, labelled controls, touch targets, visible status text, readable Telugu/Devanagari and resilient 360px layouts. Use seeded synthetic demo data and a documented, consistent baseline. Test rollback and concurrent writes with file-backed SQLite. Use pytest for accounting, API and isolation; browser automation for transcript-to-receipt and failed-network recovery; manual testing for true speech and TTS. Record environment, command, expected and actual results, limits and issue IDs in docs/TEST_REPORT.md once the test suite begins.

| Risk | Response |
|---|---|
| Docker daemon unavailable or image pull fails | Check daemon/permissions and use a Docker-enabled machine for a clean-clone run. Config rendering alone gives no runtime evidence. |
| Wispr account, word limits, network or language quality | Verify device path early, capture sample transcriptions, use explicit manual fallback and recheck the live gate before recording. |
| Platform TTS lacks requested voice | Present the same response visually and avoid claiming spoken output when unavailable. |
| Wrong amount or customer | Show explicit draft fields, clarify ambiguities and require fresh confirmation after every correction. |
| SQLite contention, restart or migration failure | Serialize writes, bound busy retries, back up the volume before migrations and make startup readiness depend on schema. |
