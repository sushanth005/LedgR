# Database schema

Proposed initial Alembic migration. No database or migrations exist yet. Use UUID text identifiers, UTC timestamps and INR integer paise. Every business-owned table carries business_id. Use unique (business_id, id) parent keys and composite foreign keys to prevent cross-tenant references. Enable SQLite foreign keys per connection.

| Table | Columns and relationships |
|---|---|
| businesses | id PK, name, category, locale, iana_timezone default Asia/Kolkata, is_demo, created_at |
| users | id PK, unique normalized email, display_name, password_hash, created_at |
| business_members | business_id and user_id composite PK/FKs. Initial role owner. |
| sessions | token_digest PK, business_id FK, nullable user_id FK for demo only, expires_at, created_at. Merchant sessions reference membership. |
| customers | id PK, business_id FK, display_name, normalized_name, created_at. Index business_id plus normalized_name. Allow duplicate names. |
| voice_drafts | id PK, business_id FK, status, revision ≥1, normalized_payload JSON, expires_at, created_at, updated_at. Index business_id/status. |
| transactions | id PK, business_id FK, nullable customer_id FK, unique source_draft_id within business, kind, positive total_paise, currency INR, occurred_at, created_at. Index business_id/occurred_at and business_id/customer_id/occurred_at. Credit and repayment require a customer. |
| payments | id PK, business_id and transaction_id FK, method cash or upi, positive amount_paise, direction in or out, verification_status, created_at. Unique business/transaction/method. Cash uses recorded and UPI defaults pending_verification. |
| ledger_entries | id PK, business_id and transaction_id FK, optional customer_id FK required for receivables, account, side debit or credit, positive amount_paise, line_number. Unique business/transaction/line_number. Index business/customer/account. |
| idempotency_records | business_id, operation, key composite PK; request_hash, transaction_id FK, created_at. Retain for the lifetime of posted transactions. |
| audit_events | id PK, business_id FK, optional actor_user_id FK, transaction_id FK, event_type, created_at. Store identifiers and structured metadata with sensitive fields excluded. |

Use schema checks for amount positivity, currency, enum values and required fields. Enforce balance across rows and cross-table consistency in the accounting service in the same write transaction. Bound individual input totals to 1,000,000,000,000 paise and guard report aggregates and integer encoding. Store normalized draft fields with bounded size and expiry. Keep posted rows append-only. Record future payment reconciliation as evidence and matches. Add aliases, products/items, inventory movements, evidence, reversal links and sync models with their feature migrations. Avoid cascade-delete of financial records.

## Postings and reporting

| Event | Debit | Credit |
|---|---|---|
| Split sale | CASH, UPI_RECORDED and/or CUSTOMER_RECEIVABLE | SALES_REVENUE for full sale total |
| Repayment | CASH and/or UPI_RECORDED | CUSTOMER_RECEIVABLE for full repayment total |
| Expense | EXPENSE | CASH or UPI_RECORDED |

Omit zero-value posting legs. Allocate only explicitly requested remainder to credit. Validate exact equality of the sale total and all allocations. Customer balance is receivable debits minus credits. Reject repayments exceeding available receivables inside the write transaction. For ₹500 split ₹200 cash, ₹200 UPI and ₹100 credit, then ₹50 cash repayment, revenue is ₹500, cash collected ₹250, UPI recorded and pending ₹200, and outstanding ₹50 above baseline. Summarize sales, expenses and inflows by period. Receivables are cumulative through the selected interval end. Pending UPI remains separate from confirmed cash and settlement.

Atomically store transaction, payments, postings, draft transition, idempotency record and audit event. Use SQLite /data/ledgr.sqlite3 on ledgr_data, with explicit revisions and consistent backups. Seed demo customers per workspace and put any seed history through normal posting logic. Initial seed data must be idempotent. Demo reset requires its own confirmed, isolated operation before exposure.
