# Database schema

Alembic revisions 0001–0005 are implemented. Identifiers are UUID text. SQLite stores UTC epoch seconds and integer INR paise. Every business-owned table carries business_id. Composite keys and foreign keys constrain tenant references. SQLite foreign keys are enabled per connection and the file uses WAL.

| Table | Columns and relationships |
|---|---|
| businesses | id PK, name, category, locale, timezone set to Asia/Kolkata at creation, is_demo, created_at |
| users | id PK, unique normalized email, display_name, password_hash, created_at |
| business_members | business_id and user_id composite PK/FKs. Each registered merchant starts with one owned workspace. |
| sessions | token_digest PK, business_id FK, nullable user_id FK for demo only, expires_at, created_at. Merchant sessions reference membership. |
| customers | id PK, business_id FK, display_name, normalized_name, created_at. Index business_id plus normalized_name. Allow duplicate names. |
| customer_aliases | id PK, business_id and customer_id scoped FK, display_name, normalized_name, created_at. Unique business_id/normalized_name. Only explicitly confirmed or synthetic demo aliases are stored. |
| voice_drafts | id PK, business_id FK, status, revision ≥1, payload JSON containing interpretation and exact preview, expires_at, created_at, updated_at. Index business_id/status. |
| transactions | id PK, business_id FK, nullable customer_id FK, unique source_draft_id within business, kind, positive total_paise, currency INR, occurred_at, created_at. Index business_id/occurred_at and business_id/customer_id/occurred_at. Credit and repayment require a customer. |
| payments | id PK, business_id and transaction_id FK, method cash or upi, positive amount_paise, direction in or out, verification_status, created_at. Unique business/transaction/method. Cash uses recorded and UPI defaults pending_verification. |
| ledger_entries | id PK, business_id and transaction_id FK, optional customer_id FK required for receivables, account, side debit or credit, positive amount_paise, line_number. Unique business/transaction/line_number. Index business/customer/account. |
| idempotency_records | business_id, operation, key composite PK; request_hash, transaction_id FK, created_at. Retain for the lifetime of posted transactions. |
| audit_events | id PK, business_id FK, optional actor_user_id FK, transaction_id FK, event_type, created_at. Store identifiers and structured metadata with sensitive fields excluded. |
| products | Revision 0002. id PK, business_id FK, display_name, unit in g/ml/count, optional unit_price_paise, created_at. |
| product_names | Revision 0002. Composite PK business_id/product_id/normalized_name, display_name and scoped product FK. Stores canonical name and confirmed catalog aliases. An alias can match more than one product. |
| transaction_products | Revision 0002. One optional product annotation per transaction. Scoped product and transaction FKs, snapshot display_name, unit and nullable positive quantity. Update and delete are blocked. |
| reversals | Revision 0003. Original transaction PK and workspace-scoped approval key, with the posting timestamp. Opposite entries are appended to the same transaction with line numbers offset by 100. Reversal rows are immutable. |
| simulated_sms_evidence | Revision 0004. Workspace-scoped reference, INR paise, timestamp and optional unique payment association. Messages are parsed without retaining the raw text. |
| inventory_items | Revision 0005. Opt-in product tracking with low-stock threshold in base units and nullable purchase price in paise per base unit. |
| stock_movements | Revision 0005. Immutable signed base-unit changes. Adjustment keys are unique per workspace. Sales and reversals link to the original transaction with distinct reasons. |

Schema checks enforce positive bounded amounts, currency, enum values and required fields. The accounting service enforces balance across rows and checks that computed receivables cover repayments immediately before posting. Individual inputs are capped at 1,000,000,000,000 paise. Posted rows are append-only, enforced by SQLite update/delete triggers. Cloud sync models remain deferred.

## Postings and reporting

| Event | Debit | Credit |
|---|---|---|
| Split sale | CASH, UPI_RECORDED and/or CUSTOMER_RECEIVABLE | SALES_REVENUE for full sale total |
| Repayment | CASH and/or UPI_RECORDED | CUSTOMER_RECEIVABLE for full repayment total |
| Expense | EXPENSE | CASH or UPI_RECORDED |

Omit zero-value posting legs. Allocate only explicitly requested remainder to credit. Validate exact equality of the sale total and all allocations. Customer balance is receivable debits minus credits. Reject repayments exceeding available receivables inside the write transaction. For ₹500 split ₹200 cash, ₹200 UPI and ₹100 credit, then ₹50 cash repayment, revenue is ₹500, cash collected ₹250, UPI recorded and pending ₹200, and outstanding ₹50 above baseline. Summarize sales, expenses and inflows by period. Receivables are cumulative through the selected interval end. Pending UPI remains separate from confirmed cash and settlement.

Confirmation atomically stores the transaction, optional product annotation, payments, postings, draft transition, idempotency record and audit event under a SQLite write lock. Compose stores the file at /data/ledgr.sqlite3 on ledgr_data. Alembic runs before readiness. New demo creation seeds customers, products and aliases in one transaction per workspace. Upgrading an existing workspace leaves its catalog empty. Demo history, reset and reconciliation are deferred.

## PostgreSQL deployment compatibility

The existing revisions 0001–0005 also initialize an empty PostgreSQL database. Paise amounts and Unix timestamps use BIGINT there and retain SQLite INTEGER storage locally. Inventory quantities stay within their existing bounds. Both engines enforce the existing constraints and immutable-record triggers. A transaction-scoped advisory lock serializes PostgreSQL writers and startup migrations. Existing SQLite data stays in its volume and requires a separate transfer if it is needed in Neon.
