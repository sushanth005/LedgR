# Round 2 implementation plan

The flagship demonstration serves Indian micro-businesses, starting with Telugu-speaking kirana, hardware and repair merchants. A merchant dictates, reviews and corrects a split sale, explicitly confirms it, observes receivables and records a repayment. The prototype runs on Android-sized and desktop browsers against persistent data. The deadline recorded in the requirements is 30 November 2026, 11:59 PM IST.

## Delivery order

P0 is the release gate. Estimates are focused engineering time and exclude device setup, Docker downloads and submission production. Start the real-device dictation check alongside runtime setup. Keep the journal and draft service independent so parser work can start against fixtures while accounting tests run.

| ID | Priority | Dependencies | Effort | Status | Files, steps and acceptance / required verification |
|---|---|---|---|---|---|
| P0-T01 | P0 | None | Done | TESTED | Read all 33 sections, inspect the workspace, verify provider docs and review the seven documents for consistent contracts, priorities and handover. |
| P1-T01 | P0 | P0-T01 | Done | TESTED | Initialize frontend, backend and configuration directories with build entry points. Verify inventory and Compose configuration. |
| P1-T02 | P0 | P1-T01 | Done | TESTED | Built both images without .env or app credentials. Verified localhost:3000 HTML, JS asset and proxied health by HTTP. Compose created the named volume. Recreated containers using existing images and verified health again. |
| P1-T03 | P0 | P1-T02 | Done | TESTED | Implemented Alembic, SQLite readiness, auth, isolated demo, customers and confirmed aliases. Verified migration on restart, logout, parallel demos, duplicate names and cross-workspace isolation. |
| P2-T01 | P0 | P1-T03 | Done | TESTED | Implemented balanced postings for split sales, repayments and expenses. Verified invalid amounts, journal balance, immutable postings, rollback and concurrent overpayment prevention. |
| P3-T01 | P0 | P1-T01 | 1–2 h | IMPLEMENTED_UNTESTED | In frontend/src/components/VoiceCopilot.tsx and lib/wisprFlow.ts, focused editable input with OS-specific Wispr Flow shortcuts, manual text/sample fallback, and browser TTS with honest missing-voice notice. Live physical Wispr Flow dictation and audible regional TTS verification pending on host device. |
| P4-T01 | P0 | P1-T03 | Done | TESTED | Implemented deterministic transcript fixtures for English, Telugu, Hindi and mixed input. Verified duplicate matches, code switching, non-posting inquiries and ambiguous amounts. Live speech remains part of P3-T01. |
| P4-T02 | P0 | P2-T01, P4-T01 | Done | TESTED | Implemented persisted drafts, contextual edits, cancellation and revision-bound approval. Verified stale and cancelled drafts, ambiguous edits, rollback and exact keyed replay. |
| P4-T03 | P0 | P4-T01, P4-T02 | Done | TESTED | Added scoped product matching, quantities, clarification recovery, read-only queries, and localized speech text. Verified migration, refusal to save unapproved drafts, rollback, exact replay and 21 backend tests. Antigravity owns UI and live device integration. |
| P5-T01 | P0 | P3-T01, P4-T03 | Done | TESTED | Implemented movable, expandable, semi-transparent VoiceCopilot with 10 states, DraftPreviewCard, InquiryCard, product/customer clarification chips, replace:true restatements, explicit voice/button confirmation, cancellation, browser TTS and auto-refresh. Verified via Chromium E2E on http://localhost:3000 (split sale, corrections, voice save, Sugar 250g cancel, Hindi repayment, queries, 390px mobile & 1280px desktop). |
| P7-T01A | P0 | P2-T01, P4-T02 | Done | TESTED | Implemented dashboard and scoped customer and transaction read APIs. Verified IST boundaries, empty demo figures, pagination and repayments excluded from revenue. |
| P7-T01 | P0 | P5-T01, P7-T01A | Done | TESTED | Dashboard, Transactions (All/Cash/UPI/Credit filters & receipt modal), Customers and CustomerDetail connected to tested backend APIs with automatic live refresh after confirmed voice transactions. Verified in Chromium E2E. |
| P8-T01 | P0 | P5-T01 | Done | TESTED | Browser fault injection verified draft restoration, transcript retention, offline confirmation controls and replay of a committed approval with lost response. |
| P4-T04 | P0 | P4-T03, P5-T01, P3-T01 | Device check | BLOCKED | Desktop/mobile browser acceptance and keyless Docker persistence passed. Phase 4 acceptance remains open for live Wispr Flow and audible device TTS. See docs/TEST_REPORT.md. |
| P4-T05 | P0 | P4-T01, P4-T02 | Done | TESTED | Composed spoken English, Telugu, Hindi and common Romanised numbers before classification. Verified all ten transcripts, ambiguity safeguards and the structured desktop/mobile browser preview. The live device gate remains in P4-T04. |
| P4-T06 | P0 | P4-T05 | Done | TESTED | Billed-and-paid phrasing produces the expected ₹500/₹200/₹300 preview. Verified matching and unresolved customers in API tests and visible amounts in both browser viewports. |
| P4-T07 | P0 | P4-T06 | Done | TESTED | Suggest unfamiliar names and add or match the reviewed customer inside a sale draft. Verify separate bill approval, repeat name reuse, and desktop/mobile browser flow. |
| P4-T08 | P0 | P4-T07 | Done | TESTED | Save unnamed cash/UPI bills with a null customer ID, including generic customer wording. Keep customer approval requirements for credit and repayments. |
| P5-T02 | P0 | P5-T01 | Done | TESTED | Database-driven business assistant, including recorded UPI, all-time expenses and low stock backed by P5-T05. |
| P5-T03 | P0 | P5-T02 | Done | TESTED | Approved compensating reversals, audit, history badges and net dashboard treatment. |
| P5-T04 | P0 | P5-T03 | Done | TESTED | Simulated inbox, timestamp matching, duplicate prevention and ambiguous selection. |
| P5-T05 | P0 | P5-T04 | Done | TESTED | Per-product settings, regional voice quantities, approved stock movements, sale and reversal inventory updates, and low-stock queries. |
| P5-T06 | P0 | P5-T05 | Done | TESTED | Scoped outstanding-balance reminder preview and explicit WhatsApp handoff. |
| P5-T07 | P0 | P5-T06 | Done | TESTED | Recover the latest draft across storage fallback, offline replay and container recreation. |
| P5-T08 | P0 | P5-T07 | Done | TESTED | Romanised Hindi and Telugu queries, spoken signs after reversals, and localized core controls. Passed integrated browser and backend checks. |
| P9-T01 | P0 | P7-T01, P8-T01, P4-T04 | 2–3 h | IN_PROGRESS | README, accounting/security/dependency/roadmap docs and demo script are written. Release acceptance still requires the physical device gate in docs/TEST_REPORT.md. |
| P9-T01A | P0 | P9-T01 | Done locally | TESTED | 55 backend tests, TypeScript, standard keyless Compose, and the isolated Edge desktop and mobile suite passed. Required device and publication gates remain in P9-T01 and P9-T02. Feature development is frozen. |
| P9-T02 | P0 | P9-T01 | 2–3 h | IN_PROGRESS | Six-page selectable-text pitch draft and timed demo script are available. Record the ≤3-minute demo after the device gate, then publish the video and repository with authorization. Verify organiser originality and AI rules and ≥300 meaningful original app lines. Cover market with sourced claims, risks and go-to-market. Publication depends on available accounts and authorization. |
| P6-T01 | P1 | P9-T01 | 3–4 h | DEFERRED | Simulated SMS evidence and matching; explicitly label the source, test duplicate refs, exact amount and time, ambiguity and mismatch. Core UPI remains pending until evidence exists. |
| P7-T02 | P1 | P9-T01 | 4–8 h | DEFERRED | Multi-item sales, richer catalogue vocabulary and advanced reporting remain outside the Phase 5 implementation. |
| P2-T02 | P1 | P9-T01 | 2–3 h | TESTED | Confirmed demo reset rotates the session into a fresh workspace and retains the original journal. Auditable reversals shipped in P5-T03. |
| P8-T02 | P1 | P9-T01 | 2–3 h | DEFERRED | Expand local recovery to an installable cached shell and managed queue. Test offline launch, expiry/logout and queued replay. |
| P10-T01 | P2 | Round 2 stable | Re-estimate | DEFERRED | Finale native Android packaging, system overlay, bank SMS access, verified offline multilingual ASR and authenticated cloud sync with conflict handling. Validate device permissions, on-device operation and replay/isolation. |

Protect startup and the live voice-to-ledger path first. Delay polish, inventory, reminders, advanced widget positioning, simulated SMS, AI, advanced reporting, multi-branch and supplier tools. Track P1 separately. A typed sample can verify parser behaviour during provider trouble. Live dictation still requires evidence for the submission gate.

Unlisted task blockers are dependency gates in the table. Track environment failures in PROJECT_STATE.md. Section 26 of the requirements places simulated reconciliation, reversals, inventory and richer dashboards after the core slice despite references to them in earlier sections. Preserve pending UPI status and the ability to review and cancel unposted drafts in P0. Record which of the remaining requirements were deferred in the submission materials.

## Flagship acceptance fixture

With a synthetic Ramesh account and a known baseline, dictate “రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.” Change cash to ₹250 and check that residual credit becomes ₹50 and previous approval is stale. Dictate a second correction back to ₹200 to restore ₹100 credit. Say “Save చెయ్యి” and verify the revision-specific receipt and pending UPI badge. Record a ₹50 cash repayment. The changes from baseline must be ₹500 sales, ₹250 cash collected, ₹200 UPI recorded and pending, and ₹50 outstanding. Confirm the same values through the dashboard and a today's-sales query. Repeat on a clean workspace after restart. Include separate Telugu, Hindi and English speech cases and document what happened when noise or ambiguity affected dictation.

## Decisions and operating constraints

[Architecture](docs/ARCHITECTURE.md), [schema](docs/DATABASE_SCHEMA.md) and [API](docs/API_REFERENCE.md) specify the implementation contracts. Round 2 deploys through Compose on localhost. Optional public deployment requires TLS, hardened cookies, access controls and protection for merchant data. Browser-only recovery replays operations against the same local backend. Cloud synchronisation belongs to the finale.

Prioritise keyboard access, labelled controls, touch targets, visible status text, readable Telugu/Devanagari and resilient 360px layouts. Test rollback and concurrent writes with file-backed SQLite. Use unittest and FastAPI TestClient for accounting, API and isolation, browser automation for transcript-to-receipt and failed-network recovery, and manual testing for live speech and TTS. Record environment, command, expected and actual results, limits and issue IDs in docs/TEST_REPORT.md.

| Risk | Response |
|---|---|
| Docker daemon unavailable or image pull fails | Check daemon/permissions and use a Docker-enabled machine for a clean-clone run. Config rendering alone gives no runtime evidence. |
| Wispr account, word limits, network or language quality | Verify device path early, capture sample transcriptions, use explicit manual fallback and recheck the live gate before recording. |
| Platform TTS lacks requested voice | Present the same response visually and avoid claiming spoken output when unavailable. |
| Wrong amount or customer | Show explicit draft fields, clarify ambiguities and require fresh confirmation after every correction. |
| SQLite contention, restart or migration failure | Serialize writes, bound busy retries, back up the volume before migrations and make startup readiness depend on schema. |

### Product audit follow-up

P9-PA01 (P0, TESTED locally) covers browser route inspection, core three-language interface and voice acceptance regressions. P9-PA02 (TESTED locally) delivers the feature matrix, recorded evidence and readiness handover. Physical Wispr Flow and regional TTS, video and publication remain open release gates. Native Android, cloud and advances remain outside this bounded implementation unless their accounting/device acceptance can be verified.

P9-PA03 (P1, TESTED locally) adds inventory search, scoped customer name editing and actionable dashboard summaries. Alias filtering, preserved receivables, workspace isolation and desktop/mobile Edge passed. Continue independent financial and live device verification before submission.

P9-R01 (P0, TESTED locally) covers final financial and full-stack regression. Acceptance includes the exact multilingual sequence, balanced paise postings, idempotency, evidence boundaries and persistence. 62 backend tests, TypeScript, production build and both Edge viewports with restart passed. Physical device evidence stays a separate release gate.

P9-D01 (P0, TESTED locally) verifies the source-only build, independent zero-key startup, clean SQLite volume, browser acceptance and non-deleting Compose down/up persistence. Source-only build, plain auto-build in a new project, port 3000 browser health, isolated down/up and exact Edge transcript runs passed. Device evidence and publication have separate acceptance gates.

P9-C01 (TESTED locally) covers optional Neon-compatible PostgreSQL, Render startup and same-origin Vercel routing. Local SQLite/Compose and TLS PostgreSQL 17 smoke passed. Hosted Neon, Render and Vercel acceptance follows docs/DEPLOYMENT.md.
