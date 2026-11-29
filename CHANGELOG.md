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
