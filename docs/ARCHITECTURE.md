# Round 2 architecture

The backend flow and storage are implemented. The frontend and live dictation sections describe the target. PROJECT_STATE.md records implementation and test status.

- React, Vite and TypeScript provide an Android-first web interface that also works for desktop judging. Add Tailwind CSS and Lucide as UI work needs them. Use React Router for screen navigation. Recharts and installable PWA capabilities follow the core slice. Keep Android packaging compatible with a future Capacitor wrapper.
- FastAPI and Pydantic expose versioned REST contracts. SQLAlchemy with Alembic handles relational persistence and explicit migrations. SQLite in a named Docker volume keeps startup self-contained. Optional PostgreSQL now uses the same schema revisions and financial contracts.
- Build static assets with Node and serve them through Nginx on localhost:3000. Proxy relative /api requests to FastAPI on the private Compose network. Ship locked dependencies as each module is added. Readiness checks should expose migration or storage failures.
- Use a single SQLite writer service. Startup runs Alembic before readiness and enables WAL and foreign keys. Mutations acquire a write lock with BEGIN IMMEDIATE and a five-second busy timeout before rechecking balances, revisions and keys. Back up via SQLite's backup facility.

```mermaid
flowchart LR
  A[Wispr Flow client] --> B[Focused browser text field]
  B --> C[Same-origin REST API]
  C --> D[Deterministic intent and entity extraction]
  D --> E[Business-scoped draft and revision]
  E --> F[Review, correction and explicit approval]
  F --> G[Accounting service]
  G --> H[(SQLite ledger and audit)]
  H --> I[Reports and receipts]
```

## Voice and screens

The widget focuses a native editable field and asks the user to trigger their installed Wispr Flow client. The desktop default push-to-talk bindings documented by the vendor are Ctrl+Win on Windows and Fn on most Macs. Vendor docs also describe the Android Flow Bubble; the demo target is desktop and LedgR native Android integration is finale work. The flow relies on text insertion and has no browser recording-state signal. The provider can require sign-in, microphone permissions and network. Show a manual typing/paste path and labelled sample transcripts when unavailable. Use opt-in browser speech synthesis when the device has an appropriate voice. Log neither raw audio nor speech transcripts by default. [Wispr Flow first dictation](https://docs.wisprflow.ai/articles/6409258247-starting-your-first-dictation) · [Wispr Flow hands-free requirements](https://docs.wisprflow.ai/articles/6391241694-use-flow-hands-free)

Welcome launches a demo workspace or registration/login. Home shows daily revenue, cash, recorded UPI, pending UPI, receivables and expenses. Transactions lists records and receipt details. Customers shows balances and credit/repayment history. A shared voice panel stays available across all three screens. Maintain independent transcript, draft, saving and committed states. During a connection loss, IndexedDB retains workspace-scoped drafts or exact in-flight approval requests. Retry the same operation only within the same workspace and session, surface stale conflicts, and render saved status after commit receipt only.

## Trust and accounting

The backend resolves workspace from an opaque session. Use random token digests, salted scrypt password hashes from Python's standard library, an HttpOnly SameSite cookie, Secure on TLS, same-origin checks on mutations, bounded input and no broad CORS. Scrypt keeps password hashing independent of an additional package. Demo sessions use isolated synthetic workspaces. The parser emits proposed intents only. The posting service revalidates all amounts and ownership before committing. Pending UPI is recorded as such and never implies settlement. Reports derive from postings in the business timezone. Optional external AI would propose text interpretations behind the same validation boundary.

Phase 5 reversals append opposite ledger lines and an audit event under the original transaction ID. Report periods use the reversal posting time for those lines. Tracked product sales and reversals update stock in the same database transaction as the ledger. Simulated SMS evidence lives in a separate matching table and never changes bank verification. Payment reminder previews read the current credit balance and hand off to WhatsApp only after merchant review.

## Review scope and locale

The frontend dictionary in interfaceLanguage.tsx reads the persisted workspace locale. The voice widget labels use that interface locale while its speech-language selector remains independent. The backend uses the transcript or explicit speech locale for language interpretation and response. Reminder edits are client-side and only feed the approved sharing URL. No expanded financial model or table migration is required for these refinements.

## Optional cloud deployment

Render can run the same API against PostgreSQL through psycopg with verified TLS. PostgreSQL stores money and epoch values as BIGINT. A transaction-scoped advisory lock protects the same check-and-write boundaries as SQLite BEGIN IMMEDIATE, including migrations. PostgreSQL triggers protect immutable journals, payments, reversals, stock movements and audit records. Browser requests remain same-origin through Vercel rewrites. [Deployment](DEPLOYMENT.md)
