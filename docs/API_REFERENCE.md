# Frontend–backend API contract

Target contract. The bootstrap exposes only GET /api/health. Business operations will use /api/v1 and JSON. Same-origin clients send the session cookie. The server derives business and actor from session. Public entries are health, registration, login and demo creation. Money fields are JSON integers in INR paise. Dates use YYYY-MM-DD in business time and timestamps use ISO 8601 UTC.

| Method and path | Request | Success response |
|---|---|---|
| GET /api/health | None | 200 health object, initially status ok. Add storage readiness in P1-T03 and use 503 when unavailable. |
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
| GET /api/v1/customers/{id} | None | 200 Customer with recent Receipts; page full history through customer_id filter on transactions |

- Session carries business_id, business_name, locale, timezone, is_demo and nullable user_id. Customer carries id, display_name and outstanding_paise. Receipt carries transaction_id, customer_id (nullable), kind, total_paise, credit_paise, occurred_at and payments with method, amount_paise, direction and verification_status. Cash collected and UPI collected include incoming repayments. Net cash is signed physical cash movement. Pending UPI counts incoming pending amounts in range.
- Draft carries kind=draft, id, revision, status, intent, customer_id (nullable), nullable total_paise, cash_paise, upi_paise and credit_paise, clarification and candidate_customers. States are clarification_required, awaiting_confirmation, cancelled, committed and expired. Any change to a draft increments revision. Inquiry carries kind=inquiry, intent and message, plus data when a supported query returns recorded metrics. Unsupported and ambiguous mutation intent requests clarification.
- A clarification may be resolved by a transcript that uniquely names a candidate. Support an explicit customer selection by accepting customer_id in place of transcript on a draft turn. Validate ownership, refresh the preview and increment the revision. If a customer is missing, add them through the customer endpoint before resuming the draft.
- Confirmation approval is an object with source=transcript and text, or source=button for an explicit visual approval. Accept transcript approval only as an affirmative command in the current context. Dictation insertion alone never commits. A stale revision returns 409. Use a fresh key after a new review or correction. For a lost response retry the same scoped key with the same body and path. Check successful keyed replay before rejecting a committed draft. A reused key with a changed request returns 409.
- Domain errors use an error object containing code, message and optional field_errors. 401 means session missing or expired. 403 means origin or operation disallowed. 404 covers inaccessible or unknown IDs. 409 covers stale_draft, terminal_draft, insufficient_receivable and idempotency_conflict. 422 covers invalid inputs or invalid splits. 503 covers unavailable storage and retryable write contention. Use opaque, stable pagination cursors and bound list limits.
- FastAPI OpenAPI should be served under /api/openapi.json once business endpoints are added. Validate the frontend against committed API shapes and verify scoped access, stale requests, duplicate commits and error recovery.
