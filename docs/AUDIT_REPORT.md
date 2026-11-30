# Independent Technical, FinTech Security & QA Audit Report — LedgR

**Audit Date:** 2026-11-30 08:00 IST  
**Scope:** Independent evaluation of the checked-out LedgR workspace against [docs/PRODUCT_REQUIREMENTS.md](PRODUCT_REQUIREMENTS.md), [IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md), [PROJECT_STATE.md](../PROJECT_STATE.md), and Round 2 hackathon submission criteria.  
**Classification:**
- **P0 (Submission Blocker):** Could directly cause hackathon evaluation failure or block submission requirements.
- **P1 (Major Defect):** Functional, security, parser, UX, or contract defect affecting real merchant workflows or deployment.
- **P2 (Improvement):** Hardening, polish, maintainability, or documentation consistency improvement.

---

## 1. Directly Observed Verification Baseline

The following checks were executed directly against the workspace on 2026-11-30:

| Check | Command | Observed Result |
|---|---|---|
| Backend unit & API suite | `python -m unittest discover -s tests -v` (in `backend/`) | **PASS** — `49` tests ran in `4.345s`, all `OK` (`TestClient` + temporary SQLite). |
| Frontend type check | `npx tsc --noEmit` (in `frontend/`) | **PASS** — `0` TypeScript errors. |
| Frontend production build | `npx vite build --emptyOutDir` (in `frontend/`) | **PASS** — built `dist/assets/index-Cu5U2ll4.js` (`736.54 kB`) and `index-DuZfDVlY.css` (`43.05 kB`) in `5.63s`. |
| Docker Compose validation | `docker compose config --quiet` | **PASS** — exit code `0`. |
| Docker container runtime state | `docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"` | `ledgr-phase4-e2e-frontend-1` (`127.0.0.1:3031->80`) and `ledgr-phase4-e2e-backend-1` (`healthy`) are `Up`. Default port `3000` containers (`ledgr-frontend-1`, `ledgr-backend-1`) are `Exited (255)`. |
| Git working tree | `git status --short` & `git log -n 5 --oneline` | Branch `main` at `5611a5b` (3 commits ahead of `origin/main`) with **30 modified** and **17 untracked** uncommitted files. |
| Live Wispr Flow & device TTS | Manual check (`P3-T01`, `P4-T04`, `TEST_REPORT.md` `E2E-09`) | **NOT_RUN / BLOCKED** — browser E2E (`tests/voice_e2e.py`) uses `page.keyboard.insert_text()` and a mocked `TTS_FIXTURE`. |

---

## 2. Audit Matrix Across All Review Dimensions

| Audit Dimension | Assessment | Summary |
|---|---|---|
| Financial calculations & ledger consistency | **Strong** | Integer paise (`MAX_PAISE = 10**12`), balanced double-entry postings, SQLite `UPDATE`/`DELETE` immutability triggers, and compensating reversals (`+100` line offset) are verified across 49 backend tests. |
| Split payments & repayments | **Mostly strong (1 P1 bug)** | Repayment overpayment blocked inside `BEGIN IMMEDIATE`; repayment leg edits preserve the other leg; switching tender on a single-tender sale (`cash` -> `UPI`) breaks balance (`[P1-02]`). |
| Duplicate transaction prevention | **Strong** | Business-scoped `Idempotency-Key` + `request_hash`, `UniqueConstraint("business_id", "source_draft_id")`, and IndexedDB/`localStorage` pending-confirmation replay prevent duplicates. |
| Explicit merchant confirmation | **Strong** | Revision-bound `/confirm`, strict `APPROVALS` whitelist, disabled confirm button during clarification, and separate customer-creation vs. bill-approval steps. |
| Contextual correction behaviour | **P1 defects** | Resolving an underspecified credit cue (`"Credit ₹100"`) raises `422 restate_transaction` (`[P1-02]`); trailing `?` hijacks transactions into read-only inquiries (`[P1-01]`). |
| Multilingual parser limitations | **P1 defects** | Missing regional unit inflections (`కిలోల`, `గ్రాము`, `మిల్లీలీటర్లు`) & containers (`packets`) corrupt monetary parsing (`[P1-04]`); narrow `EXPENSE` vocabulary misclassifies `"Electricity bill"` as a sale (`[P1-03]`); comma after name breaks `NAME_BEFORE_BILL` (`[P1-03]`). |
| Database integrity | **Strong (1 P2 gap)** | WAL, `PRAGMA foreign_keys=ON`, `busy_timeout=5000`, and immutability triggers on posted tables; `simulated_sms_evidence.payment_id` lacks a composite `(business_id, payment_id)` FK (`[P2-06]`). |
| API compatibility | **Consistent** | `/api/v1` endpoints align with `docs/API_REFERENCE.md` and `frontend/src/api.ts`; `locale` is omitted on registration (`[P1-06]`) and `/turns` (`[P2-02]`). |
| Authentication & business isolation | **Strong isolation (P1 availability/TLS risks)** | All routes enforce session `business_id` scoping; `128 MiB` `scrypt` per login risks OOM under concurrency (`[P1-09]`); missing `--proxy-headers` breaks HTTPS/TLS reverse proxies (`[P1-07]`). |
| Actual Wispr Flow integration | **P0 blocker** | Honest focused-`<textarea>` + OS shortcut guide implemented, but live physical microphone insertion and audible `te-IN`/`hi-IN` TTS remain `NOT_RUN` (`[P0-02]`). |
| Docker startup without secrets | **Strong** | Keyless startup with zero `.env` or API keys and automatic Alembic `0001–0005` upgrade; port `3000` containers are currently stopped (`[P0-01]`). |
| Data persistence | **Strong** | Named Docker volume `ledgr_data` + IndexedDB/`localStorage` snapshot recovery; no PWA service worker for offline app-shell reload (`[P2-04]`). |
| Security & privacy | **Good baseline (P1/P2 gaps)** | Salted `scrypt`, SHA-256 session digests, `HttpOnly` `SameSite=Lax` cookies, `Cache-Control: no-store`, no backend transcript logging; missing merchant data export (`[P1-08]`) and logout cleanup of local voice feed (`[P2-03]`). |
| Non-functional / missing UI elements | **P1 gaps** | Missing Settings/Data Export page, Dashboard date filters/trend charts, Transactions search/date/reversal UI, Customer alias creation UI, repayment unmatched-customer selector, and mobile `pb-24` padding on Phase 5 pages (`[P1-05]`, `[P1-08]`). |
| Submission readiness | **Not ready (P0 blockers)** | Uncommitted/unpushed Phase 5 work (`[P0-01]`), unverified Wispr Flow gate (`[P0-02]`), 5 missing required docs + stub `README.md` + unstarted video/pitch PDF (`[P0-03]`), and Demo Mode discrepancies (`[P0-04]`). |

---

## 3. Prioritised Findings

### P0 — Submission Blockers

#### [P0-01] Uncommitted & Unpushed Phase 4 Follow-up and Phase 5 Changes; Port 3000 Stack Exited
- **Severity:** P0 (Submission Blocker)
- **Affected Files / State:**
  - Working tree on `main` (`5611a5b`), ahead of `origin/main` by 3 commits, with 30 modified and 17 untracked files (including `backend/app/inventory.py`, `backend/app/reconciliation_api.py`, `backend/app/reversal_api.py`, `backend/app/number_normalization.py`, `backend/migrations/versions/0003–0005`, `frontend/src/pages/InventoryPage.tsx`, `frontend/src/pages/ReconciliationPage.tsx`).
  - `docker-compose.yml` (`ledgr-frontend-1` and `ledgr-backend-1` on port `3000` are `Exited (255)`).
- **Reproduction Steps:**
  1. Run `git status --short` in the repository root -> observe 47 uncommitted files.
  2. Run `docker ps -a` -> observe `ledgr-frontend-1` (`127.0.0.1:3000->80`) and `ledgr-backend-1` are `Exited (255)`.
- **Impact:** Evaluating the public GitHub repository (`PRODUCT_REQUIREMENTS.md` §2) or connecting to `http://localhost:3000` right now will either test stale Phase 4 code or fail to reach the app on port `3000`.
- **Suggested Corrections:**
  1. Review, stage, commit, and push all verified changes to `origin/main`.
  2. Run `docker compose up -d --build --wait` on a clean checkout and verify `http://localhost:3000` and `http://localhost:3000/api/health`.

#### [P0-02] Live Wispr Flow Dictation & Audible Regional TTS Gate Remains `NOT_RUN` / `BLOCKED`
- **Severity:** P0 (Submission Blocker)
- **Affected Files:**
  - `frontend/src/components/VoiceCopilot.tsx`
  - `frontend/src/lib/wisprFlow.ts`
  - `frontend/src/lib/tts.ts`
  - `tests/voice_e2e.py` (lines 21–35, 71–77)
  - `docs/TEST_REPORT.md` (lines 26, 42, 61–67)
  - `IMPLEMENTATION_PLAN.md` (`P3-T01`, `P4-T04`)
- **Reproduction Steps:**
  1. Inspect `IMPLEMENTATION_PLAN.md` lines 16 and 24 (`P3-T01` = `IMPLEMENTED_UNTESTED`, `P4-T04` = `BLOCKED`).
  2. Inspect `tests/voice_e2e.py` -> browser checks simulate input with `page.keyboard.insert_text()` and stub speech output with `TTS_FIXTURE`.
- **Impact:** `PRODUCT_REQUIREMENTS.md` §8 and §26 mark *"Actual Wispr Flow dictation workflow on a supported environment"* as P0 Mandatory. Real microphone dictation formatting (punctuation, mixed script, noise behaviour) and audible `te-IN`/`hi-IN` TTS playback have not been witnessed or evidenced.
- **Suggested Corrections:**
  1. Execute the manual checklist in `docs/TEST_REPORT.md` (lines 61–67) using the installed Wispr Flow client (`Ctrl + Win` on Windows or `Fn` on macOS) and OS Telugu/Hindi TTS voice packs.
  2. Fix any real-dictation punctuation/phrasing issues uncovered, record exact transcripts and outcomes in `docs/TEST_REPORT.md`, and update `PROJECT_STATE.md` and `IMPLEMENTATION_PLAN.md`.

#### [P0-03] Missing Mandatory Documentation Deliverables, Outdated `README.md`, and Unstarted Submission Assets (`P9-T01`, `P9-T02`)
- **Severity:** P0 (Submission Blocker)
- **Affected Files:**
  - `README.md` (lines 1–28)
  - `IMPLEMENTATION_PLAN.md` (`P9-T01`, `P9-T02`, lines 36–37)
  - Missing files under `docs/`: `docs/ACCOUNTING.md`, `docs/DEPENDENCIES.md`, `docs/SECURITY.md`, `docs/DEMO_SCRIPT.md`, `docs/ROADMAP.md`
- **Reproduction Steps:**
  1. Compare repository files against the mandatory deliverables table in `PRODUCT_REQUIREMENTS.md` §32 (lines 2184–2201).
  2. Read `README.md`: still a 28-line Phase 1/2 stub referencing `"Open the frontend scaffold"` with no architecture summary, Wispr Flow guide, frontend/E2E test commands, or demonstration walkthrough.
  3. Confirm `docs/ACCOUNTING.md`, `docs/DEPENDENCIES.md`, `docs/SECURITY.md`, `docs/DEMO_SCRIPT.md`, and `docs/ROADMAP.md` do not exist.
  4. Confirm `P9-T01` and `P9-T02` (≤3-min public/unlisted YouTube demo video, selectable-text pitch deck PDF ≤30 pages / ≤10 MB) are `NOT_STARTED`.
- **Suggested Corrections:**
  1. Create the five missing `docs/*.md` deliverables matching the implemented codebase.
  2. Rewrite `README.md` with installation, keyless Compose startup, architecture, Wispr Flow setup, testing commands, and demo instructions.
  3. Record the ≤3-minute demo video and produce the selectable-text pitch PDF before 2026-11-30 23:59 IST.

#### [P0-04] Demo Mode Omits Sample Financial/Inventory/SMS Data and Reset Mechanism (`PRODUCT_REQUIREMENTS.md` §30)
- **Severity:** P0 (Requirement Compliance / Evaluation Risk)
- **Affected Files:**
  - `backend/app/auth.py` (`demo()`, lines 101–119)
  - `IMPLEMENTATION_PLAN.md` (`P2-T02`, line 40)
- **Reproduction Steps:**
  1. Launch a demo workspace via `"Try Demo"` (`POST /api/v1/auth/demo`).
  2. Inspect Dashboard, Transactions, Inventory, and Simulated SMS: `auth.py` seeds 3 customers (`Ramesh`, `Suresh`, `Anita`) with aliases and 2 untracked products (`Sugar`, `Rice`), but **0** historical sales, **0** outstanding credit (`₹0`), **0** inventory stock/movements, and **0** simulated SMS records.
  3. Look for a confirmed in-workspace demo reset action -> none exists (`P2-T02` is `DEFERRED`).
- **Impact:** Contradicts §30's sample dataset and reset requirements; evaluators exploring the demo before dictating see an empty `₹0` dashboard with no charts, receivables, or SMS matches. *(Note: `tests/voice_e2e.py` line 105 currently asserts empty initial demo transactions, so adding seeded data or a separate sample-loader/reset must be coordinated with E2E assertions.)*
- **Suggested Corrections:**
  1. Add a demo-only `POST /api/v1/auth/demo/reset` endpoint (and confirmation modal in the UI) restricted to `is_demo` sessions.
  2. Provide either seeded realistic baseline records or a prominent one-click `"Load Sample Shop Data"` action for judges while keeping E2E fixtures deterministic.

---

### P1 — Major Defects

#### [P1-01] Trailing `?` Hijacks Dictated Transactions into Read-Only `"question"`
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `backend/app/voice_queries.py` (`classify_query()`, lines 36–86)
  - `backend/app/draft_api.py` (`create()`, lines 138–147)
- **Reproduction Steps:**
  1. Call `POST /api/v1/drafts` with `{"transcript": "Ramesh bill ₹500, ₹200 cash?"}` (e.g., if speech dictation adds `?` on rising intonation).
  2. `classify_query()` (`voice_queries.py:38`) evaluates `asking = "?" in transcript or has(text, ASK)` -> `True`.
  3. Line 84 (`if asking or inquiry(transcript): return "question", None`) returns HTTP `200` `{"kind": "inquiry", "intent": "question", "message": "This question does not post a transaction."}` instead of creating a draft.
- **Suggested Corrections:**
  - In `classify_query()` and `parser.inquiry()`, do not treat a bare `?` as `"question"` when the utterance has clear transaction structure (e.g., `bill`/`sale`/`repayment`/`expense` + explicit tender amounts) without interrogative/bargaining cues (`price`, `discount`, `how much`, `can i pay`, etc.).

#### [P1-02] Credit Clarification Deadlock (`422 restate_transaction`) & Single-Tender Sale Method Switch Failure
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `backend/app/parser.py` (`parse_new()`, lines 210–211; `correction()`, lines 310–326)
- **Reproduction Steps:**
  1. **Credit clarification deadlock:** Call `POST /api/v1/drafts` with `{"transcript": "Ramesh bill ₹500, ₹200 cash, ₹200 UPI, credit"}`. `parse_new()` sets `amount_issue = "Specify an exact credit amount or say remaining credit."`. Send `POST /api/v1/drafts/{id}/turns` with `{"revision": 1, "transcript": "Credit ₹100"}`. `correction()` (`parser.py:310-311`) raises `422 restate_transaction` (`"Restate the complete transaction."`) because `payload["amount_issue"]` is truthy and `not missing_total`.
  2. **Single-tender sale switch:** Call `POST /api/v1/drafts` with `{"transcript": "Ramesh bill ₹50 cash"}` (`single_tender=True`, `amounts={"total": 5000, "cash": 5000}`). Send `/turns` with `{"revision": 1, "transcript": "UPI ₹50"}`. Because `parser.py:321` only clears the other tender when `payload["intent"] != "sale"`, `cash` remains `5000` alongside `upi=5000`, producing `invalid_split` (`₹100 != ₹50`).
- **Suggested Corrections:**
  1. Allow `correction()` to resolve the `"Specify an exact credit amount or say remaining credit."` issue when the turn provides `credit <amount>` or `"remaining credit"`.
  2. Allow single-tender method replacement on `sale` drafts when `single_tender=True` and the single corrected method amount equals `total`.

#### [P1-03] Narrow `EXPENSE` Vocabulary Misclassifies Bills as Sales, and Commas Break `NAME_BEFORE_BILL`
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `backend/app/parser.py` (`EXPENSE`, line 31; `NAME_BEFORE_BILL`, lines 51–54; `parse_new()`, lines 186–188)
- **Reproduction Steps:**
  1. Call `POST /api/v1/drafts` with `{"transcript": "Electricity bill ₹500 cash"}`. `"electricity"` is not in `EXPENSE` (`("expense", "rent", "खर्च", "किराया", "ఖర్చు", "అద్దె")`), while `"bill"` is in `LABELS["total"]`. Result: created with `intent: "sale"` (inflating sales revenue instead of recording an expense).
  2. Call `POST /api/v1/drafts` with `{"transcript": "ప్రియా, bill ₹500, ₹200 cash, మిగతాది ఉధార్"}`. Because `NAME_BEFORE_BILL` uses `[^,;.!?₹]+?`, the comma after `"ప్రియా"` prevents matching, so `suggested_customer_name` is omitted.
- **Suggested Corrections:**
  1. Expand `EXPENSE` with common shop expense keywords (`electricity`, `current bill`, `power`, `water`, `salary`, `wages`, `tea`, `transport`, `petrol`, `diesel`, `repair`, `కరెంట్`, `జీతం`, `बिजली`, `वेतन`, `चाय`) and check `EXPENSE` before `LABELS["total"]`.
  2. Allow an optional comma between the customer name and `billed|bill|బిల్లు|बिल` in `NAME_BEFORE_BILL`.

#### [P1-04] Missing Regional Units & Container Words Corrupt Transaction Amount Extraction
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `backend/app/number_normalization.py` (`UNITS`, lines 140–146)
  - `backend/app/catalog.py` (`extract_quantity()`, lines 77–101)
  - `backend/app/parser.py` (`allocation()`, lines 106–152)
- **Reproduction Steps:**
  1. Call `POST /api/v1/drafts` with `"రెండు కిలోల చక్కెర అమ్మాను, ₹100 నగదు"` (`కిలోల`), `"250 మిల్లీలీటర్లు oil ₹50 cash"`, or `"2 packets sugar ₹50 cash"`.
  2. `UNITS` lacks Telugu/Hindi inflected units (`కిలోల`, `గ్రాము`, `మిల్లీలీటర్లు`, `मिलीलीटर`) and packaging units (`packets`, `packs`, `bottles`, `boxes`).
  3. `extract_quantity()` leaves the quantity digit (`2` or `250`) in `money_text`, so `allocation()` sees two numbers and fails with `"Label each amount with its total, cash, UPI or credit field."`.
- **Suggested Corrections:**
  - Expand `UNITS` with singular/plural/genitive Telugu and Hindi forms, and recognize/strip non-monetary container counts (`packets`, `bottles`, `boxes`, `bags`) before `allocation()`.

#### [P1-05] Unmatched Repayment Customer & Nameless History Queries Lack Resolution Options in UI
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `frontend/src/components/voice/DraftPreviewCard.tsx` (lines 154–181)
  - `backend/app/voice_queries.py` (lines 166–168)
- **Reproduction Steps:**
  1. Dictate `"Abhiram repayment ₹100 cash"` (an unmatched/misspelled customer name). Backend returns `clarification_code: "customer_required"` with `candidate_customers: []`. `DraftPreviewCard.tsx:154` only renders customer resolution UI when `draft.intent === "sale"`, leaving no way to select an existing customer for the repayment.
  2. Submit `"Show customer transaction history"` without a customer name -> `voice_queries.py:166` sets `candidate_customers = []`, showing `"Which customer did you mean?"` with zero selectable buttons.
- **Suggested Corrections:**
  1. Add a searchable customer picker (`GET /api/v1/customers`) in `DraftPreviewCard` whenever `clarification_code === "customer_required"` and `candidate_customers.length === 0` for both `repayment` and `sale` drafts.
  2. In `voice_queries.py` (`customer_history`), populate `candidate_customers` from workspace customers when `matches` is empty (matching `payment_reminder` behaviour).

#### [P1-06] Hardcoded `"Ramesh repayment ₹"` on Dashboard & Missing Language Selector in Registration
- **Severity:** P1 (Major Defect)
- **Affected Files:**
  - `frontend/src/pages/DashboardPage.tsx` (line 197)
  - `frontend/src/pages/RegisterPage.tsx` (lines 18–189)
  - `frontend/src/contexts/AuthContext.tsx` (lines 11, 58–67)
  - `backend/app/auth.py` (`Registration.locale`, line 27)
- **Reproduction Steps:**
  1. Register a real merchant at `/register` -> no language (`locale`) selector exists in `RegisterPage.tsx`, so every registered workspace defaults to `"en"` even though `Registration` supports `en`/`te`/`hi`.
  2. On `/dashboard`, click `"Record Payment"` -> `DashboardPage.tsx:197` calls `openVoice("Ramesh repayment ₹")`, prefilling a synthetic demo customer name inside real merchant workspaces.
- **Suggested Corrections:**
  - Add a `locale` selector (`English`, `తెలుగు`, `हिन्दी`) to `RegisterPage.tsx` and pass it in `AuthContext.register()`.
  - Change `DashboardPage.tsx:197` to `openVoice("Repayment ₹")`.

#### [P1-07] Same-Origin CSRF & `Secure` Cookie Checks Fail Behind TLS Reverse Proxy
- **Severity:** P1 (Major Defect — Security & Deployment)
- **Affected Files:**
  - `backend/Dockerfile` (line 7)
  - `backend/app/main.py` (`same_origin`, lines 49–59)
  - `backend/app/auth.py` (`open_session`, lines 50–53)
  - `frontend/nginx.conf` (lines 6–10)
- **Reproduction Steps:**
  1. `nginx.conf:9` sends `X-Forwarded-Proto $scheme`, but `backend/Dockerfile:7` starts Uvicorn without `--proxy-headers`.
  2. Behind an HTTPS terminator (optional cloud deployment in `PRODUCT_REQUIREMENTS.md` §23), FastAPI sees `request.url.scheme == "http"`.
  3. `same_origin` (`main.py:53`) compares `Origin: https://<host>` against `expected = "http://<host>"` and rejects every browser `POST`/`PUT` with `403 origin_rejected`, while `open_session` sets `Secure=False`.
- **Suggested Corrections:**
  - Launch Uvicorn with `--proxy-headers --forwarded-allow-ips="*"` (or the private Docker bridge subnet) in `backend/Dockerfile`.

#### [P1-08] Missing Required Screens/Controls (§18, §20, §23) & Mobile Overlap on Phase 5 Pages
- **Severity:** P1 (Major Feature / UX Gaps)
- **Affected Files:**
  - `frontend/src/App.tsx`
  - `frontend/src/pages/DashboardPage.tsx`
  - `frontend/src/pages/TransactionsPage.tsx` (line 88, 217–277)
  - `frontend/src/pages/CustomerDetailPage.tsx` (lines 22–69, 163–201)
  - `frontend/src/pages/InventoryPage.tsx` (lines 37–40, 71–113)
  - `frontend/src/pages/ReconciliationPage.tsx` (lines 31–60)
  - `backend/app/catalog.py` (`create_product()`, lines 27–37)
- **Observed Gaps:**
  1. **No Settings / Data Export (§18.8, §23):** No `/settings` route, business profile/language editor, or merchant-controlled CSV/JSON data export.
  2. **Dashboard (§20):** Hardcoded to Today only (`api.getDashboard()` with no `from`/`to` selector for Today / Yesterday / 7 Days / This Month / Custom); lacks revenue trend line chart, customer receivables list, and low-stock alert panel.
  3. **TransactionsPage:** No date-range filter, no search, no in-modal Reversal action, and renders raw `Customer ID: <8-char-UUID>…` (`TransactionsPage.tsx:88`) instead of customer display name.
  4. **CustomerDetailPage:** No UI to add/confirm aliases despite `POST /api/v1/customers/{id}/aliases` existing; no payment reminder button; `TxCard` omits `reversed_at` and `pending_verification` badges.
  5. **InventoryPage & ReconciliationPage:** Missing `pb-24` bottom padding (overlapping mobile `BottomNav` at `390x844`); `InventoryDetail` asks shopkeepers for prices in `paise per g/ml` (e.g., `5` paise/g) instead of `₹` per kg/L; `create_product()` allows duplicate `display_name` values, making subsequent voice sales ambiguous.
- **Suggested Corrections:**
  - Implement `/settings` with profile and JSON/CSV export; wire `from`/`to` date range controls to `DashboardPage` and `TransactionsPage`; include `customer_name` in transaction receipts; add alias creation and reminder actions to `CustomerDetailPage`; add `pb-24` and rupee-friendly unit pricing to `InventoryPage`.

#### [P1-09] `128 MiB` `scrypt` Allocation per Auth Request Without Rate Limiting (OOM DoS Risk)
- **Severity:** P1 (Security / Availability)
- **Affected Files:**
  - `backend/app/auth.py` (`password_hash()`, lines 30–31)
- **Reproduction Steps:**
  1. `password_hash()` invokes `scrypt(..., n=2**17, r=8, p=1, maxmem=160*1024*1024)` (~128 MiB RAM per hash) with no rate limit or concurrency cap on `/api/v1/auth/login` and `/api/v1/auth/register`.
  2. Sending 6–8 concurrent login/register requests allocates ~1 GiB RAM and risks OOM-killing a constrained container.
- **Suggested Corrections:**
  - Tune `scrypt` to OWASP-recommended interactive cost parameters (e.g., `n=2**15, r=8, p=1` = 32 MiB or `n=2**14, r=8, p=2`) and bound concurrent auth hashing / rate-limit auth endpoints.

---

### P2 — Improvements

#### [P2-01] Internal Documentation Drift in `PROJECT_STATE.md`
- **Affected Files:** `PROJECT_STATE.md` (lines 19, 25 vs. lines 65, 143)
- **Details:** Lines 19 and 25 still state `"schema revisions 0001 and 0002"` and `"36 unittest cases"`, while lines 65 and 143 reflect revision `0005` and `49` tests.
- **Suggested Correction:** Update Section D of `PROJECT_STATE.md` to accurately list revisions `0001–0005`, Phase 5 modules, and `49` tests.

#### [P2-02] Romanised Approval Coverage & Mid-Draft Locale Switching
- **Affected Files:** `backend/app/parser.py` (`APPROVALS`, lines 37–41), `frontend/src/lib/utils.ts` (`APPROVAL_PHRASES`, lines 109–115), `frontend/src/components/VoiceCopilot.tsx` (lines 526–529)
- **Details:** Common Romanised confirmations (`"ok"`, `"okay"`, `"save cheyyi"`, `"sare"`, `"haan save karo"`) are not in `APPROVALS`/`APPROVAL_PHRASES`, and changing `localePref` mid-draft does not update the draft's speech language on `/turns`.
- **Suggested Correction:** Add verified Romanised approval phrases to both lists and allow optional `locale` on `/turns`.

#### [P2-03] Plaintext Client Transcript Feed Retained After Logout & Unpruned Expired SQLite Rows
- **Affected Files:** `frontend/src/lib/draftStorage.ts` (`clearVoiceState()`, lines 114–130), `frontend/src/contexts/AuthContext.tsx` (`logoutFn`, lines 69–72), `backend/app/auth.py`
- **Details:** `clearVoiceState` is unused; logging out leaves the plaintext conversation feed in IndexedDB/`localStorage` for that `businessId`, and expired `sessions` / `voice_drafts` rows accumulate without cleanup.
- **Suggested Correction:** Clear client voice storage on explicit logout when no unconfirmed network retry is pending, and prune expired `sessions` during auth operations.

#### [P2-04] Missing PWA Manifest & Service Worker for Offline App-Shell Reload
- **Affected Files:** `frontend/index.html`, `frontend/vite.config.ts`
- **Details:** Draft recovery works across reloads while assets are cached or tabs stay open, but there is no web app manifest or service worker for true offline launch and Android home-screen installation (§5, §21).
- **Suggested Correction:** Add a minimal `manifest.webmanifest` and static asset caching service worker (keeping `/api/` network-only).

#### [P2-05] Localhost-Only Compose Port Binding & Frontend Bundle/Icon Polish
- **Affected Files:** `docker-compose.yml` (line 5), `frontend/src/components/Sidebar.tsx` (lines 5–11), `frontend/src/components/VoiceCopilot.tsx` (lines 354–366, 458–460)
- **Details:**
  - `127.0.0.1:3000:80` prevents LAN physical-device testing (e.g., Android Wispr Flow) without modifying `docker-compose.yml`; consider `${LEDGR_BIND_HOST:-127.0.0.1}:3000:80`.
  - `Sidebar.tsx` reuses the `Receipt` icon for Transactions, Simulated SMS, and Inventory.
  - Recharts inflates the single JS bundle to `736.54 kB`; lazy-load chart/page routes.
  - Reopening `VoiceCopilot` after auto-collapse still shows the previous `"Transaction Saved"` receipt until `"New Transaction"` is clicked or a new transcript is sent.

#### [P2-06] Enforce Tenant-Scoped Composite Foreign Key on `simulated_sms_evidence.payment_id`
- **Affected Files:** `backend/app/reconciliation_schema.py` (lines 9–15), `backend/app/schema.py` (`payments`, lines 85–94)
- **Details:** `simulated_sms_evidence` enforces `ForeignKeyConstraint(["payment_id"], ["payments.id"])` without `business_id` (cross-tenant isolation is currently enforced in `reconciliation_api.py` queries). Adding `UniqueConstraint("business_id", "id")` on `payments` and a composite FK `(business_id, payment_id)` enforces tenant integrity at the schema layer as well.

---

## 4. Recommended Pre-Submission Action Sequence

1. **Fix P1 demo & parser blockers** (`[P1-01]`, `[P1-02]`, `[P1-03]`, `[P1-05]`, `[P1-06]`) so real-world dictated sales, corrections, expenses, and non-demo repayments succeed reliably.
2. **Execute & record live Wispr Flow + audible TTS verification (`[P0-02]`)** and update `docs/TEST_REPORT.md` and `PROJECT_STATE.md` (`[P2-01]`).
3. **Complete missing mandatory docs (`[P0-03]`)** (`README.md`, `docs/ACCOUNTING.md`, `docs/DEPENDENCIES.md`, `docs/SECURITY.md`, `docs/DEMO_SCRIPT.md`, `docs/ROADMAP.md`) and address Demo Mode data/reset (`[P0-04]`) plus high-visibility UI gaps (`[P1-08]`).
4. **Commit, push, and verify clean keyless Compose startup on port `3000` (`[P0-01]`)**, then record the ≤3-minute demo video and export the selectable-text pitch deck PDF.
