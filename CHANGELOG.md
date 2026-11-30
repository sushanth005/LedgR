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

## 2026-11-29 — P3-T01, P5-T01, P7-T01 frontend implementation

Implemented complete professional Android-first responsive frontend replacing the scaffold.

### New dependencies
- react-router-dom 7.6.1, lucide-react 0.468+, recharts 2.15+
- TypeScript 5.8, Tailwind CSS 4.1, @tailwindcss/vite 4.1, @vitejs/plugin-react 4.5
- @types/react 19.1, @types/react-dom 19.1

### New files
- frontend/vite.config.ts — Vite config with React, Tailwind and path aliases
- frontend/tsconfig.json — TypeScript strict configuration
- frontend/src/index.css — Tailwind base with navy/emerald theme
- frontend/src/types.ts — Shared TypeScript interfaces for all API types
- frontend/src/api.ts — Typed API client wrapping all backend endpoints
- frontend/src/lib/utils.ts — Paise formatting, date helpers, idempotency keys
- frontend/src/contexts/AuthContext.tsx — Session management with demo/login/register/logout
- frontend/src/hooks/useApi.ts — Generic data-fetching hook with loading/error/refetch
- frontend/src/components/AppLayout.tsx — Responsive layout with sidebar, bottom nav and voice copilot
- frontend/src/components/Sidebar.tsx — Desktop 256px fixed navy sidebar with nav and session info
- frontend/src/components/BottomNav.tsx — Mobile bottom nav with raised emerald mic button
- frontend/src/components/VoiceCopilot.tsx — Full voice copilot with draft lifecycle state machine
- frontend/src/components/LoadingSpinner.tsx — Emerald spinner with optional message
- frontend/src/components/ErrorState.tsx — Error display with retry button
- frontend/src/components/EmptyState.tsx — Configurable empty state with icon and optional action
- frontend/src/pages/WelcomePage.tsx — Navy gradient welcome with feature highlights and Try Demo
- frontend/src/pages/DashboardPage.tsx — Metric cards and Recharts chart from api.getDashboard()
- frontend/src/pages/TransactionsPage.tsx — Filtered transaction list from api.getTransactions()
- frontend/src/pages/CustomersPage.tsx — Searchable customer list from api.getCustomers()
- frontend/src/pages/CustomerDetailPage.tsx — Customer profile from api.getCustomer()
- frontend/src/pages/LoginPage.tsx — Login form with 48px inputs and error display
- frontend/src/pages/RegisterPage.tsx — Registration form with category dropdown

### Modified files
- frontend/src/main.tsx — Added BrowserRouter, AuthProvider, App component
- frontend/src/App.tsx — Full routing with auth-gated navigation
- frontend/index.html — Added viewport-fit, theme-color, Google Fonts
- frontend/package.json — Added all new dependencies
- frontend/Dockerfile — Copy tsconfig.json and vite.config.ts for build

### Design
- Navy (#102a43) / white / emerald (#10b981) visual identity
- Android-first responsive: mobile bottom nav, desktop sidebar at lg breakpoint
- 48px minimum touch targets on all interactive elements
- Loading skeletons, error states with retry, empty states with icons
- All financial values from backend API in integer paise, formatted with formatPaiseShort()
- No hardcoded financial values or non-functional buttons

### API integration
- Every financial screen connected to real backend APIs
- VoiceCopilot: createDraft → turnDraft → confirmDraft/cancelDraft lifecycle
- Dashboard: getDashboard() with today's metrics
- Transactions: getTransactions() with filter and cursor pagination
- Customers: getCustomers() with debounced search, getCustomer() for detail
- Auth: createDemo(), login(), register(), getSession(), logout()

### Build verification
- Vite build passes clean with 0 TypeScript errors
- Output: 672KB JS (Recharts included), 32KB CSS
- Docker Compose frontend build pending verification

### Known issues
- LEDGR-004: Transaction filter maps kind labels to payment method params
- Live dictation not yet tested on a supported device
- Browser recovery (P8-T01) not yet implemented

## 2026-11-29 — P4-T03 voice intelligence and financial processing

Added a workspace-scoped catalog with multilingual product aliases, regional quantity normalization, and immutable product snapshots committed with the existing journal. Alembic revision 0002 adds the catalog and snapshots without modifying existing transactions or drafts. New demo workspaces seed Sugar and Rice.

Added draft restatements, short clarification answers, exact spoken cancellation, read-only business questions and localized speech responses. Existing confirmation requests and idempotent replay remain compatible. Fixed a stock-question phrase that originally fell through to the generic inquiry response. No frontend or dependency changes.

All 21 backend tests passed, including upgrade of a pending legacy draft and rollback of a product-linked sale. The isolated Docker smoke passed startup, product sale, speech response, replay and product ranking. Antigravity's integration steps are in docs/API_REFERENCE.md. Live dictation and stock tracking remain pending.

## 2026-11-29 — P5-T01, P7-T01, P8-T01(partial) Phase 4 frontend voice widget & integration

Replaced the preliminary Phase 3 voice modal with a movable, expandable, semi-transparent floating voice copilot integrated with the Phase 4 backend intelligence contract and automatic UI refresh.

### New files
- `frontend/src/contexts/WorkspaceContext.tsx` — Shared `refreshVersion`, `triggerRefresh()`, `openVoice(prefill?)`, and `closeVoice()` context across all authenticated pages.
- `frontend/src/lib/wisprFlow.ts` — Verified official Wispr Flow platform guidance (`Ctrl + Win` / `Ctrl + Win + Space` on Windows, `Fn` / `Fn + Space` on macOS, Flow Keyboard / Bubble on Android/iOS) and multilingual sample transcripts.
- `frontend/src/lib/tts.ts` — Opt-in Web Speech `speechSynthesis` playback helper (`en-IN`, `hi-IN`, `te-IN`) with mute/replay controls and honest missing-voice visual fallback.
- `frontend/src/lib/draftStorage.ts` — Workspace-scoped IndexedDB persistence (`ledgr_voice_recovery`) for active draft IDs, unsent transcript text, conversation feed, and interrupted confirmation `Idempotency-Key` payloads, plus `localStorage` widget position and TTS state.
- `frontend/src/components/voice/DraftPreviewCard.tsx` — Extracted transaction preview card with validated/pending status badges, product + regional quantity badges, customer/product/payment clarification selectors, restatement helper, explicit confirmation and cancellation controls.
- `frontend/src/components/voice/InquiryCard.tsx` — Structured read-only query result card for sales/cash/expenses, week-over-week comparison, outstanding credit rankings, customer history, catalog prices, top products, and ambiguous query candidate chips.

### Modified files
- `frontend/src/types.ts`, `frontend/src/api.ts`, `frontend/src/lib/utils.ts` — Updated types and API client for Phase 4 drafts (`clarification_code`, `product`, `candidate_products`, `product_quantity`, `speech`, `locale`, `replace`), inquiries, and products; added `formatQuantity()` and `isExplicitApprovalPhrase()` normalization matching backend `parser.py`; fixed `kindLabel()` for payment methods.
- `frontend/src/components/VoiceCopilot.tsx` — Implemented pointer-draggable `VoiceFab` + `VoiceCopilot` panel with viewport `ResizeObserver` clamping, compact/expanded toggle, semi-transparent glass styling, all 10 interaction states, single focused `<textarea>` routing edits/cancellations/queries to `/turns` and explicit affirmative commands (`Confirm`, `Save చెయ్యి`, `हाँ सेव करो`, etc.) to `/confirm`, `stale_draft` recovery, lost-confirm idempotency replay, and auto-collapse + `triggerRefresh()` on commit.
- `frontend/src/components/AppLayout.tsx`, `frontend/src/components/BottomNav.tsx` — Connected `WorkspaceProvider` and implemented functional mobile `More` menu sheet with workspace info and Logout.
- `frontend/src/pages/DashboardPage.tsx`, `TransactionsPage.tsx`, `CustomersPage.tsx`, `CustomerDetailPage.tsx`, `RegisterPage.tsx` — Wired `refreshVersion` auto-refresh, connected quick-action buttons to `openVoice()`, fixed `TransactionsPage` filter chips (`All`/`Cash`/`UPI`/`Credit`) to match backend `method` contract (preventing 422 errors), added accessible `role="dialog"` receipt modal, displayed product snapshots and pending UPI verification labels, removed nested `<main>` tags, disabled Recharts bar animation delay, and aligned registration password `minLength={8}`.

### Verification
- `python -m unittest discover -s tests -v`: 21/21 backend tests passed (2.338s).
- `npx tsc --noEmit` & `npx vite build`: 0 TypeScript errors; production bundle built (`dist/`).
- `docker compose up -d --build --wait`: both services built and healthy on `http://localhost:3000`.
- Chromium E2E verified Welcome/Demo, movable/expandable semi-transparent Voice Copilot, flagship Telugu split sale + 2 corrections + spoken confirmation, Sugar 250g sale + cancel, Hindi repayment + clarification + confirm, read-only queries, persistent unfinished draft across `page.reload()`, auto-refresh across Dashboard/Transactions/Customers, and `1280x800` + `390x844` responsive layouts. Live physical Wispr Flow microphone dictation, audible `te-IN` TTS playback, and offline network-drop simulation remain pending on a configured host device.

## 2026-11-29 — P4-T04 integrated acceptance and fixes

- Preserved submitted text until parsing succeeds and retained draft references through failed restore requests. Persisted the exact approval before sending it and kept draft actions disabled while its outcome was unknown. Fixed delayed focus overwriting the saved state.
- Corrected split repayment edits so changing one tender preserves the other. Added scoped query candidate selection that leaves an open transaction draft unchanged. TTS now waits for a matching language voice and renders a visual fallback when none is available.
- Added the repeatable voice browser suite and split repayment regression test. All 22 backend tests, TypeScript, keyless Compose build, desktop/mobile browser acceptance and persistence after recreation passed. Live microphone insertion and audible regional voice remain the Phase 4 acceptance gate. No schema or production dependency changes.

## 2026-11-29 — P4-T05 spoken-number parsing

The voice parser previously folded Unicode digits only and depended on limited sale keywords. Added deterministic number composition before intent classification for draft creation and corrections, plus contextual shopping, payment and credit vocabulary. The original transcript remains available separately. INR words and paise are handled without floating-point accounting, and supported quantities, phone numbers, dates and references are kept out of the monetary interpretation.

Added a visible note for split totals calculated from cash and UPI, and script aliases for new demo customers. Explicit revision-bound approval and the accounting engine are unchanged. All ten reported transcripts passed API regression tests. The full 36-test backend suite, type checking and the isolated desktop/mobile browser suite passed. No schema, runtime dependency or API-key changes.

## 2026-11-29 — P4-T06 billed-and-paid voice phrasing

Recognize “billed” as a sale cue and phrases such as “in cash” and “via UPI” as payment labels after an amount. The reported pattern now previews ₹500 total, ₹200 cash and ₹300 credit. If no customer matches, the amounts remain visible and approval waits for customer selection.

## 2026-11-29 — P4-T07 new customers in voice bills

Suggest an unfamiliar name from a spoken bill or follow-up. The copilot lets the merchant review the name and add or match the customer inside the current draft. The API creates and attaches the customer in one revision-checked database operation. The merchant still separately confirms the bill.

## 2026-11-29 — P4-T08 walk-in voice bills

Generic wording such as “a customer”, “unknown customer” and “walk-in customer” no longer triggers customer creation on a fully paid bill. Confirmed walk-in cash and UPI sales use a null customer ID. Credit and repayments still require a customer account.

## 2026-11-29 — P5-T02 assistant reports

Added recorded UPI and historical total-expense questions, localized spoken UPI totals and sample prompts to the existing copilot.

## 2026-11-29 — P5-T03 transaction reversal

Added immutable reversal records, compensating postings and scoped approval replay. The copilot shows the financial impact before confirmation. Dashboard and history reflect the reversal without deleting the original.

## 2026-11-29 — P5-T04 simulated SMS

Added a synthetic inbox, amount and reference extraction, a 15-minute matching window, one-to-one matched payments and explicit ambiguous selection. Ledger UPI remains pending real verification.

## 2026-11-29 — P5-T05 inventory

Added product tracking settings, base-unit stock history, purchase and selling prices, and reviewable voice adjustments. Approved tracked sales decrement stock and approved sale reversals restore it. Low-stock answers use actual movements and thresholds.

## 2026-11-29 — P5-T06 payment reminders

Added scoped voice customer selection and a localized outstanding-balance message preview. The approval link opens WhatsApp with prefilled text so the merchant can choose a contact and send it.

## 2026-11-30 — P5-T07 offline recovery

Recovery chooses the newer workspace snapshot across IndexedDB and local storage. Added a browser storage-failure regression and verified preserved input, exact-key confirmation retry and Docker recreation on both viewports.

## 2026-11-30 — P5-T08 multilingual controls and Phase 5 verification

Added Romanised Hindi and Telugu query vocabulary and speech-locale hints. Localized core dictation and bill approval controls through the existing language selector. Spoken amounts now retain the minus sign on negative net reports after reversals. All 49 backend tests, TypeScript, keyless Compose builds and both Edge viewports with container recreation passed.

## 2026-11-30 — Submission audit fixes

- Repaired dictated statement punctuation, approval safety, credit clarification, tender swaps and regional expense, customer and quantity recognition.
- Added scoped customer selection options, registration language, report date controls and names, receipt reversal, alias and reminder actions, mobile spacing and merchant-readable inventory prices.
- Added optional synthetic demo data and approved demo reset, workspace profile and scoped JSON export, canonical HTTPS origin configuration, and bounded scrypt concurrency.
- Replaced the scaffold README and added the five release guides plus a selectable-text pitch draft. Live device evidence, video and publication remain open. See docs/TEST_REPORT.md for executed checks.

Verification passed with 55 backend tests, TypeScript, standard keyless Compose and isolated Edge desktop/mobile including container recreation. The final mobile smoke covered sample setup, profile/export, receipt reversal, inventory price conversion, repayment selection and demo reset.

## 2026-11-30 — Product-level audit and focused refinements

- Routed saved business language through a shared interface dictionary for navigation, primary screen labels and copilot actions. Kept speech interpretation separate.
- Accepted the complete Telugu/English approval in both frontend and server allowlists. Added goods-purchased vocabulary, three-quarter quantities and dozen units. Made advance and prepayment transcripts read-only until a separate liability model exists.
- Made reminders editable with an accessible label and a share link built from merchant-reviewed text. Corrected the expense heading for selected dates and documented optional Compose settings in .env.example.
- Added the four product audit reports and the 15-scenario verification matrix. Captured desktop and Android-sized visual evidence. The real-device and public submission checks remain open.

Verification: 58 backend tests, TypeScript, the keyless build, both Edge suites with container recreation, and the ten-width dashboard/copilot bounds sweep all passed.

## 2026-11-30 — Customer, inventory and dashboard completion

Added scoped name editing and inventory alias search. Added date-scoped recent receipts and current low-stock alerts to the dashboard. Localized the new controls and key chart/action labels. Improved narrow form input sizing after reviewing mobile captures. Backend regression passed 59 tests. TypeScript, production build and final desktop/mobile Edge acceptance passed.

## 2026-11-30 — Final financial and full-stack regression

Hardened simulated SMS ingestion against mismatched payment rails and incomplete references. Added the exact spoken-word correction workflow, balanced posting and audit assertions, full sample-workspace restart coverage, seven regional conversions and regional reminder checks. Passed 62 backend tests, TypeScript, production build and Edge desktop/mobile with isolated container recreation. Device dictation, audible regional playback and submission verification remain open.

## 2026-11-30 — Clean Docker release verification

Switched the frontend image to npm ci with the committed lockfile and tightened ignores for local environment files, database derivatives and new test artifacts. Passed tracked-source no-cache build, plain project auto-build, non-deleting down/up persistence and Edge desktop/mobile acceptance including exact transcript accounting. Finalised the setup and demo instructions. Verified the public remote is older than the local candidate. Live device evidence, video and publication remain open.

## 2026-11-30 — Optional Render, Vercel and Neon deployment

Added verified-TLS PostgreSQL, BIGINT monetary storage, equivalent migration guards and transaction serialization. Added a PORT-aware backend container launcher, Render Blueprint, exact origin CORS and a Vercel API/SPA rewrite template. SQLite Compose stays the local default. Verified 65 backend tests, PostgreSQL 17 TLS smoke, TypeScript and production build, and isolated desktop/mobile SQLite browser regression. Hosted provider provisioning and verification remain pending.
