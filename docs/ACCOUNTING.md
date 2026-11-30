# Accounting

All monetary values are integer paise. A draft records the original transcript, interpretation and reviewed values. Pending drafts contribute nothing to sales, balances or stock. Approval must name the current revision. The server validates amounts, allocation, business scope and receivable limits under SQLite's write lock, then stores the transaction, payments, ledger, audit event and applicable stock movement in one transaction.

| Event | Debits | Credits |
| --- | --- | --- |
| Sale | Cash, recorded UPI, customer receivable | Sales revenue |
| Expense | Expense | Cash or recorded UPI |
| Repayment | Cash or recorded UPI | Customer receivable |
| Reversal | Original credits | Original debits |

A ₹500 sale split into ₹200 cash, ₹200 UPI and ₹100 credit increases revenue by 50,000 paise and the customer's receivable by 10,000 paise. A ₹25 repayment lowers the receivable to 7,500 paise. It does not increase sale revenue. A reversal preserves the original receipt and posts compensating lines. Reversing a sale whose credit has already been partly repaid may require reversing that repayment first to preserve a nonnegative receivable.

An idempotency key allows retrying the same approved draft without duplicate journal entries. UPI entries are pending verification. Simulated SMS matches are evidence in the demo and leave the underlying UPI verification status unchanged. Dashboards use the workspace's calendar dates and show outstanding credit as of the selected end date.
