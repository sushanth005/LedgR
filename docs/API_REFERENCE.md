# Frontend–backend API contract

For reversal selection, send “Reverse last transaction” to the draft endpoint. The read-only result includes up to ten eligible receipts. After review, POST /api/v1/transactions/{id}/reverse with `{"approval":"reverse"}` and an Idempotency-Key header. The receipt includes reversed_at. Replaying the same approval returns the same reversal. A second key or reversal that would leave negative receivables returns 409.

GET /api/v1/reconciliation/sms lists simulated evidence. POST the same path with `message` and ISO 8601 `received_at` including a timezone. One eligible UPI payment within ±15 minutes can match automatically. Multiple matches return candidates for POST /api/v1/reconciliation/sms/{id}/match with `payment_id`. References and matched payments are unique. Simulated evidence leaves bank verification pending.

GET /api/v1/inventory lists catalogue items and current stock. PUT /api/v1/inventory/{id}/settings accepts low_threshold, nullable purchase_price_paise and nullable unit_price_paise (selling price per base unit). GET /api/v1/inventory/{id}/movements lists history and aliases. POST that path with signed integer delta in the product base unit, `approval: "adjust_stock"` and an Idempotency-Key to post a reviewed change. Voice “Add stock అర కిలో sugar” returns a preview only. Tracking is opt-in. Approved sales and reversals update tracked stock in the same database transaction as the ledger.

Send “Payment reminder for Ramesh” to the draft endpoint for a read-only `payment_reminder` result. Select an ambiguous or unnamed customer by resubmitting with `query_customer_id`. Positive balances return a localized `reminder_text` for preview. The merchant approves the handoff to WhatsApp and sends the message there. LedgR records no delivery status. [WhatsApp Click to Chat](https://faq.whatsapp.com/5913398998672934/)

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
| POST /api/v1/drafts/{id}/turns | revision, exactly one of transcript, customer_id, product_id, new_customer_name. Optional replace for transcript. | 200 revised or cancelled Draft, or read-only Inquiry with current Draft unchanged |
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
- An unresolved sale can include `suggested_customer_name`. After name review, send its current revision and `new_customer_name` to /turns. This attaches one exact workspace match or creates and attaches a customer atomically. Multiple matches require selection. This does not post the sale.
- An unnamed, fully paid cash or UPI sale can be confirmed with a null customer_id. Generic labels such as “walk-in customer” do not create a customer. Credit and repayment drafts require a customer.
- Confirmation approval is an object with source=transcript and text, or source=button for an explicit visual approval. Accept transcript approval only as an affirmative command in the current context. Dictation insertion alone never commits. A stale revision returns 409. Use a fresh key after a new review or correction. For a lost response retry the same scoped key with the same body and path. Check successful keyed replay before rejecting a committed draft. A reused key with a changed request returns 409.
- Domain errors use an error object containing code, message and optional field_errors. 401 covers invalid or missing credentials. 403 covers rejected origins. 404 covers inaccessible or unknown IDs. 409 covers stale_draft, draft_not_ready, terminal_draft, insufficient_receivable and idempotency_conflict. 422 covers invalid inputs or approval. 503 covers unavailable storage and retryable write contention. Pass next_cursor back unchanged. The default limit is 20 and the maximum is 100.
- Each demo starts a fresh isolated shop with synthetic customers and aliases, zero historical sales, and a seven-day session. Merchants can register once per email, then log in to the same workspace.
- OpenAPI is available at /api/openapi.json and Swagger UI at /api/docs. Browser clients should use the same origin as the site.

## Voice widget handoff

The backend receives final text. It performs no audio capture, transcription or TTS playback. Send text from the focused input after dictation or typing. Use speech.text as the optional device TTS utterance and speech.locale as its BCP 47 language tag. Accepted draft locales are en, hi, te and their -IN forms. Without an override the backend detects Telugu or Devanagari script and selected Romanised vocabulary, with English as the default. The draft retains its speech language through reviews, cancellation and confirmation. Query turns pick their language from that turn's text. Show clarification and numeric preview fields on screen even when TTS is available.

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

When recovering locally, keep the original confirmation payload and key scoped to the same workspace. The client chooses the newer IndexedDB or local-storage snapshot. A local draft or uncertain network response is never a committed receipt.

### Read-only responses

An Inquiry carries kind=inquiry, intent, message and speech. A read-only turn also returns the unchanged draft. Render message or the structured data for the given intent. Candidate arrays can be present if the query needs a more specific name. Re-submit the question with a unique name or alias.

For a candidate button, POST the question to /api/v1/drafts with one selected ID. Use query_customer_id for customer history or credit and query_product_id for catalog price. The backend rejects selectors on transaction requests and returns 404 for records from another workspace. This call returns a read-only result and keeps any open transaction draft unchanged.

| Question family | Data |
|---|---|
| Sales, expenses, cash and UPI for today, yesterday, this week or last week | The same metrics object as GET /dashboard for the selected date range. Weeks start Monday in the business timezone. An unqualified “total expenses” covers all recorded dates. Recorded UPI and pending UPI are reported separately. Reversal postings affect the period in which they are posted; a net amount can be negative. |
| Outstanding credit or highest pending credit | outstanding_paise and up to ten customers with balances. A named customer query returns a customer object. The highest query can also return customer. |
| Recent customer history | customer and transactions, with up to ten receipts |
| This week vs last week sales | current and previous dashboard metrics |
| Catalog price | product with nullable unit_price_paise |
| Top-selling tagged products | from, to and up to ten products with id, display_name, unit, quantity and sales_paise. Default period is today. |
| Low stock | inventory list with tracked quantities at or below their configured thresholds. Unsupported questions return speech and message. |

Draft and correction requests accept spoken number words in English, Telugu and Hindi, common Romanised variants, mixed-language phrases, Telugu and Devanagari digits, Indian grouping, and rupee and paise expressions. Normalisation uses a separate parser input and keeps the submitted transcript intact for entity matching. No raw transcript is added to the ledger.

Explicit cash and UPI amounts without a separately stated total can produce a sum marked with `total_inferred: true`. The preview displays this before approval. A stated total without a payment method, a credit sale without a customer, and a product quantity without a price all require clarification. Recognized dates, phone numbers and references do not supply the amount.

The backend accepts supported regional quantities and stores them in grams, millilitres or whole items. One catalog product may be attached to a sale. New demos include Sugar and Rice with Telugu and Hindi aliases, plus script aliases for the seeded customers. Existing demos can add aliases using the customer alias endpoint.

## Audit stabilization contracts

- `POST /api/v1/auth/demo` accepts optional `{"sample_data":true}`. The default remains a fresh ledger with demo customers and products. Explicit sample selection creates an isolated workspace with synthetic approved fixture activity, tracked stock and simulated evidence.
- `POST /api/v1/auth/demo/reset` requires an authenticated demo session and `{"approval":"reset_demo"}`. Optional `sample_data:true` loads fixtures into the replacement workspace. HTTP 201 returns the new session and rotates the cookie. A merchant session returns 403. Previous records are retained.
- `PUT /api/v1/workspace/profile` accepts `{"business_name":"My Shop","locale":"hi"}`. Supported locales are `en`, `te` and `hi`. HTTP 200 returns the updated session view. `GET /api/v1/workspace/export` returns an authenticated JSON attachment with a format version, timestamp, workspace and scoped records. Auth credentials, draft text, user identifiers and approval keys are omitted.
- Transaction GET endpoints include `customer_name` or null. Existing confirmation receipts and idempotent replays retain their response shape. Catalogue creation returns HTTP 409 with `product_name_in_use` for a duplicate normalized product name in the same business.
- Dictation statement punctuation can open a draft even with a trailing question mark. An interrogative approval such as `Confirm?` returns 422 with no financial write. A transcript correction can supply an exact missing credit or explicit remainder. Nameless customer history exposes a bounded customer candidate list.
- `LEDGR_PUBLIC_ORIGIN` optionally fixes the expected HTTPS origin for write requests and sets Secure session cookies. Local usage needs no setting. Concurrent password hashing beyond the per-process slot returns HTTP 503 with `authentication_busy`.

## Product audit refinements

Transcript approval accepts the complete phrase `సరే, save చెయ్యి.` as an explicit command. The latest draft revision and stable idempotency key remain required. Clearly stated advances or prepayments return a read-only inquiry with intent `advance_unavailable` and localized speech. Such transcripts do not open a sale or repayment draft. The workspace profile locale powers the interface independently of the optional speech locale on voice requests.

## Catalogue search and customer editing

- `GET /api/v1/inventory?q=<term>` optionally filters by a normalized substring of a product name or confirmed alias within the session workspace. Missing or empty `q` returns the existing catalogue response.
- `PUT /api/v1/customers/{id}` accepts `{"display_name":"New name"}` and returns the updated customer summary. Another business's ID returns 404. A name already confirmed as another customer's alias returns 409. The existing customer ID, confirmed aliases and all ledger postings are preserved.
- Dashboard recent transactions and stock alerts use the existing scoped transaction and inventory routes. Recent transactions use the selected dashboard dates. Low-stock alerts use current tracked quantity and each product's threshold.

Simulated bank credit input must explicitly contain UPI and one reference identifier of 5–40 letters, digits or hyphens with at least one digit. Non-UPI, outgoing or incomplete messages return HTTP 422 without creating an evidence record. A simulated match never upgrades the UPI payment's independent verification status.
