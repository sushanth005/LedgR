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
| POST /api/v1/drafts | transcript, optional locale and read-only query selector | 201 Draft for a transaction or 200 Inquiry for a query or unsupported input |
| GET /api/v1/drafts/{id} | None | 200 Draft |
| POST /api/v1/drafts/{id}/turns | revision, exactly one of transcript, customer_id, product_id. Optional replace for transcript. | 200 revised or cancelled Draft, or read-only Inquiry with current Draft unchanged |
| POST /api/v1/drafts/{id}/confirm | Idempotency-Key header; revision, approval | 201 Receipt; exact replay returns 200 with the same Receipt |
| POST /api/v1/drafts/{id}/cancel | revision | 200 cancelled Draft |
| GET /api/v1/dashboard | from and to inclusive dates, default today | 200 metrics with from, to, timezone, sales_paise, cash_collected_paise, upi_collected_paise, upi_pending_paise, expenses_paise, outstanding_paise, net_cash_paise |
| GET /api/v1/transactions | optional from, to, method, cursor, limit | 200 items of Receipt and next_cursor |
| GET /api/v1/transactions/{id} | None | 200 Receipt |
| GET /api/v1/customers | optional q, cursor, limit | 200 items of Customer and next_cursor |
| POST /api/v1/customers | display_name | 201 Customer scoped to the current workspace |
| POST /api/v1/customers/{id}/aliases | alias, confirmed true | 201 with customer_id, alias and confirmed. Conflicting names return 409. |
| GET /api/v1/customers/{id} | None | 200 Customer with aliases and recent_transactions. Page full history through customer_id on transactions. |
| GET /api/v1/products | optional q and limit | 200 object with items of Product. Search matches product names and aliases. |
| POST /api/v1/products | display_name, unit, optional unit_price_paise and aliases | 201 Product with aliases |

- Session carries business_id, business_name, locale, timezone, is_demo and nullable user_id. Customer carries id, display_name and outstanding_paise. Receipt carries transaction_id, customer_id (nullable), kind, total_paise, credit_paise, occurred_at and payments with method, amount_paise, direction and verification_status. Cash collected and UPI collected include incoming repayments. Net cash is signed physical cash movement. Pending UPI counts incoming pending amounts in range.
- Draft carries kind=draft, id, revision, status, intent, nullable customer_id and total_paise, integer cash_paise, upi_paise and credit_paise, nullable clarification and clarification_code, candidate_customers and speech. A matched customer adds customer_name. Product-related drafts also carry nullable product, candidate_products and, when known, product_quantity with quantity and unit. Older stored previews may omit clarification_code and customer_name. Product uses id, display_name, unit and nullable unit_price_paise. A selected draft product also includes quantity, which can be null. Receipts and transaction history can include a product snapshot with id, display_name, unit and quantity.
- Resolve ambiguity with a transcript that uniquely names a candidate, or send customer_id or product_id on a draft turn. The server validates ownership and refreshes the preview. Create a missing customer or product through its endpoint, then select its ID. Catalog unit_price_paise is per base unit, and is never substituted for a missing transaction amount.
- Confirmation approval is an object with source=transcript and text, or source=button for an explicit visual approval. Accept transcript approval only as an affirmative command in the current context. Dictation insertion alone never commits. A stale revision returns 409. Use a fresh key after a new review or correction. For a lost response retry the same scoped key with the same body and path. Check successful keyed replay before rejecting a committed draft. A reused key with a changed request returns 409.
- Domain errors use an error object containing code, message and optional field_errors. 401 covers invalid or missing credentials. 403 covers rejected origins. 404 covers inaccessible or unknown IDs. 409 covers stale_draft, draft_not_ready, terminal_draft, insufficient_receivable and idempotency_conflict. 422 covers invalid inputs or approval. 503 covers unavailable storage and retryable write contention. Pass next_cursor back unchanged. The default limit is 20 and the maximum is 100.
- Each demo starts a fresh isolated shop with synthetic customers and aliases, zero historical sales, and a seven-day session. Merchants can register once per email, then log in to the same workspace.
- OpenAPI is available at /api/openapi.json and Swagger UI at /api/docs. Browser clients should use the same origin as the site.

## Voice widget handoff

The backend receives final text. It performs no audio capture, transcription or TTS playback. Send text from the focused input after dictation or typing. Use speech.text as the optional device TTS utterance and speech.locale as its BCP 47 language tag. Accepted draft locales are en, hi, te and their -IN forms. Without an override the backend detects Telugu or Devanagari script and otherwise uses English. The draft retains its speech language through reviews, cancellation and confirmation. Query turns pick their language from that turn's text. Show clarification and numeric preview fields on screen even when TTS is available.

### Conversation states

| State | Widget action |
|---|---|
| clarification_required | Render clarification and available choices. Send a short answer, a scoped ID selection or a full same-intent restatement. Disable confirmation. |
| awaiting_confirmation | Render the latest amounts, customer and product. Accept a correction, request cancellation or ask the merchant to explicitly approve the displayed revision. |
| committed | Show the receipt after a successful confirm response. If the response was lost, replay that approval using the same body, path and Idempotency-Key. |
| cancelled | Discard the active draft locally. A subsequent sale or repayment starts a new draft. |
| expired | Start a new draft. The previous draft expires 24 hours after creation. |

Each accepted correction, ID selection and cancellation increments the revision. A read-only inquiry leaves revision and draft unchanged. On a stale_draft response, GET the draft and show the latest revision for review. Never retry a stale approval on the new revision automatically. Commit retains the approved revision for exact replay. A confirm response is a Receipt with speech added. Read-only history receipts omit speech.

### Example requests

Start a split sale. If no session exists, first POST an empty JSON object to /api/v1/auth/demo.

```json
{"transcript":"రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.","locale":"te-IN"}
```

POST that body to /api/v1/drafts. A new demo should receive an awaiting_confirmation draft at revision 1 with 50000 total, 20000 cash, 20000 UPI and 10000 credit in paise. Use the returned ID for later requests.

```json
{"revision":1,"transcript":"Cash ₹250"}
```

POST to /api/v1/drafts/{id}/turns. Expect revision 2 and recalculated credit of 5000. Other supported turns include a bare amount when the total was missing, “cash” for a known total with unspecified payment, and a product quantity such as “అర కిలో”. To repair ambiguous initial terms, use `{"revision":2,"transcript":"<complete corrected transcript>","replace":true}`. Use exactly one of transcript, customer_id or product_id. An exact cancellation phrase such as “cancel draft”, “రద్దు చేయి” or “रद्द करो” cancels the current draft through /turns. A button can use /cancel with only revision.

An ordinary transcript turn never approves a draft. If the merchant says an explicit approval such as “confirm”, “save చెయ్యి” or “हाँ सेव करो” after reviewing it, route that text to POST /api/v1/drafts/{id}/confirm with a new Idempotency-Key header:

```json
{"revision":2,"approval":{"source":"transcript","text":"save చెయ్యి"}}
```

For an explicit UI click send `{"revision":2,"approval":{"source":"button"}}`. Ambiguous and negated utterances must stay in the review flow. Pending UPI is recorded in the receipt as pending_verification. Use one key per explicit approval attempt, and reuse it with the exact payload on network retry.

### Read-only responses

An Inquiry carries kind=inquiry, intent, message and speech. A read-only turn also returns the unchanged draft. Render message or the structured data for the given intent. Candidate arrays can be present if the query needs a more specific name. Re-submit the question with a unique name or alias.

For a candidate button, POST the question to /api/v1/drafts with one selected ID. Use query_customer_id for customer history or credit and query_product_id for catalog price. The backend rejects selectors on transaction requests and returns 404 for records from another workspace. This call returns a read-only result and keeps any open transaction draft unchanged.

| Question family | Data |
|---|---|
| Sales, expenses and cash for today, yesterday, this week or last week | The same metrics object as GET /dashboard for the selected date range. Weeks start Monday in the business timezone. |
| Outstanding credit or highest pending credit | outstanding_paise and up to ten customers with balances. A named customer query returns a customer object. The highest query can also return customer. |
| Recent customer history | customer and transactions, with up to ten receipts |
| This week vs last week sales | current and previous dashboard metrics |
| Catalog price | product with nullable unit_price_paise |
| Top-selling tagged products | from, to and up to ten products with id, display_name, unit, quantity and sales_paise. Default period is today. |
| Low stock or unsupported question | speech and message. Live stock balances are outside this phase. |

The parser accepts written digits in English, Telugu and Devanagari, supported payment and intent terms across all three languages, mixed-language phrases, and catalog quantities in grams, millilitres or whole items. One catalog product may be attached to a sale. New demo shops include Sugar and Rice with Telugu and Hindi aliases. Existing demo shops can add catalog records or start a new demo to get the new seeds.
