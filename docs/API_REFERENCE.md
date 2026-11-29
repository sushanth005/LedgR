# Frontend–backend API contract

Implemented Round 2 API. Business operations use /api/v1 and JSON. Same-origin clients send the HttpOnly ledgr_session cookie. The server derives business and actor from the session. Health, registration, login and demo creation are public. Logout is safe to repeat. Money fields are integer INR paise. Dates use YYYY-MM-DD in business time and timestamps use ISO 8601 UTC.

| Method and path | Request | Success response |
|---|---|---|
| GET /api/health | None | 200 with status ok after migration and storage probe, or 503 on an unavailable database |
| POST /api/v1/auth/register | email, password, display_name, business_name, category, locale | 201 Session and Set-Cookie |
| POST /api/v1/auth/login | email, password | 200 Session and Set-Cookie |
| POST /api/v1/auth/demo | Empty object | 201 Session and Set-Cookie for fresh demo workspace |
| GET /api/v1/auth/session | None | 200 Session |
| POST /api/v1/auth/logout | None | 204 and expired cookie |
| POST /api/v1/drafts | transcript | 201 Draft for a mutation or 200 Inquiry for read-only input |
| GET /api/v1/drafts/{id} | None | 200 Draft |
| POST /api/v1/drafts/{id}/turns | revision, transcript | 200 revised Draft, or read-only Inquiry with current Draft unchanged |
| POST /api/v1/drafts/{id}/confirm | Idempotency-Key header; revision, approval | 201 Receipt; exact replay returns 200 with the same Receipt |
| POST /api/v1/drafts/{id}/cancel | revision | 200 cancelled Draft |
| GET /api/v1/dashboard | from and to inclusive dates, default today | 200 metrics with from, to, timezone, sales_paise, cash_collected_paise, upi_collected_paise, upi_pending_paise, expenses_paise, outstanding_paise, net_cash_paise |
| GET /api/v1/transactions | optional from, to, method, cursor, limit | 200 items of Receipt and next_cursor |
| GET /api/v1/transactions/{id} | None | 200 Receipt |
| GET /api/v1/customers | optional q, cursor, limit | 200 items of Customer and next_cursor |
| POST /api/v1/customers | display_name | 201 Customer scoped to the current workspace |
| POST /api/v1/customers/{id}/aliases | alias, confirmed true | 201 with customer_id, alias and confirmed. Conflicting names return 409. |
| GET /api/v1/customers/{id} | None | 200 Customer with aliases and recent_transactions. Page full history through customer_id on transactions. |

- Session carries business_id, business_name, locale, timezone, is_demo and nullable user_id. Customer carries id, display_name and outstanding_paise. Receipt carries transaction_id, customer_id (nullable), kind, total_paise, credit_paise, occurred_at and payments with method, amount_paise, direction and verification_status. Cash collected and UPI collected include incoming repayments. Net cash is signed physical cash movement. Pending UPI counts incoming pending amounts in range.
- Draft carries kind=draft, id, revision, status, intent, nullable customer_id and total_paise, integer cash_paise, upi_paise and credit_paise, nullable clarification and candidate_customers. States are clarification_required, awaiting_confirmation, cancelled, committed and expired. Drafts expire 24 hours after creation. Turns and cancellation increment the revision. Commit retains the approved revision for replay. Inquiry carries kind=inquiry, intent and message, plus data for today's-sales queries or draft for a read-only turn on an existing draft.
- Resolve customer ambiguity with a transcript that uniquely names a candidate, or send customer_id in place of transcript on a draft turn. The server validates ownership and refreshes the preview. If a customer is missing, create the customer before resuming. Corrections such as “Cash ₹250” and “Cash ₹250 కాదు, ₹200.” revise one amount. “Cash” resolves an unspecified repayment method. Restate unparseable initial amounts in a new draft. Draft creation and correction never post ledger entries.
- Confirmation approval is an object with source=transcript and text, or source=button for an explicit visual approval. Accept transcript approval only as an affirmative command in the current context. Dictation insertion alone never commits. A stale revision returns 409. Use a fresh key after a new review or correction. For a lost response retry the same scoped key with the same body and path. Check successful keyed replay before rejecting a committed draft. A reused key with a changed request returns 409.
- Domain errors use an error object containing code, message and optional field_errors. 401 covers invalid or missing credentials. 403 covers rejected origins. 404 covers inaccessible or unknown IDs. 409 covers stale_draft, draft_not_ready, terminal_draft, insufficient_receivable and idempotency_conflict. 422 covers invalid inputs or approval. 503 covers unavailable storage and retryable write contention. Pass next_cursor back unchanged. The default limit is 20 and the maximum is 100.
- Each demo starts a fresh isolated shop with synthetic customers and aliases, zero historical sales, and a seven-day session. Merchants can register once per email, then log in to the same workspace.
- OpenAPI is available at /api/openapi.json and Swagger UI at /api/docs. Browser clients should use the same origin as the site.
