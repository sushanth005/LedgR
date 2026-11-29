from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.main import create_app
from app.reports import boundaries
from app.schema import audit, drafts, idempotency, ledger, payments, transactions

API = "/api/v1"


class BackendTest(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.db = Path(folder) / "ledger.sqlite3"
        self.app = create_app(self.db)
        self.client = self.enterContext(TestClient(self.app))
        demo = self.post("/auth/demo", {})
        self.assertEqual(demo.status_code, 201, demo.text)
        self.ramesh = self.client.get(API + "/customers", params={"q": "Ramesh"}).json()["items"][0]

    def post(self, path, data, **kwargs):
        return self.client.post(API + path, json=data, **kwargs)

    def draft(self, text, expected="awaiting_confirmation"):
        result = self.post("/drafts", {"transcript": text})
        self.assertEqual(result.status_code, 201, result.text)
        draft = result.json()
        self.assertEqual(draft["status"], expected, draft)
        return draft

    def turn(self, draft, **fields):
        response = self.post(f"/drafts/{draft['id']}/turns", {"revision": draft["revision"], **fields})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def confirm(self, draft, key, approval=None, client=None):
        response = (client or self.client).post(
            f"{API}/drafts/{draft['id']}/confirm",
            json={"revision": draft["revision"], "approval": approval or {"source": "button"}},
            headers={"Idempotency-Key": key},
        )
        return response

    def count(self, table):
        with self.app.state.engine.connect() as connection:
            return connection.scalar(select(func.count()).select_from(table))

    def test_mixed_sale_corrections_repayment_and_aggregates(self):
        draft = self.draft("రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.")
        self.assertEqual((draft["total_paise"], draft["credit_paise"]), (50000, 10000))
        self.assertEqual(self.count(transactions), 0)
        changed = self.turn(draft, transcript="Cash ₹250")
        self.assertEqual(changed["credit_paise"], 5000)
        self.assertEqual(self.confirm(draft, "stale").json()["error"]["code"], "stale_draft")
        final = self.turn(changed, transcript="Cash ₹250 కాదు, ₹200.")
        self.assertEqual(final["credit_paise"], 10000)
        self.assertEqual(self.confirm(final, "bad", {"source": "transcript", "text": "do not save"}).status_code, 422)
        approval = {"source": "transcript", "text": "Save చెయ్యి."}
        first = self.confirm(final, "sale", approval)
        self.assertEqual(first.status_code, 201, first.text)
        replay = self.confirm(final, "sale", approval)
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.json(), first.json())
        self.assertEqual(self.confirm(final, "sale").json()["error"]["code"], "idempotency_conflict")
        self.assertEqual(self.confirm(final, "new-key").json()["error"]["code"], "terminal_draft")
        self.assertEqual(first.json()["payments"][1]["verification_status"], "pending_verification")
        repayment = self.draft("रमेश ने पुराना उधार ₹५० चुकाया", "clarification_required")
        repayment = self.turn(repayment, transcript="not cash")
        self.assertEqual(repayment["status"], "clarification_required")
        repayment = self.turn(repayment, transcript="नकद")
        self.assertEqual(self.confirm(repayment, "repayment").status_code, 201)
        report = self.client.get(API + "/dashboard").json()
        self.assertEqual({name: report[name] for name in (
            "sales_paise", "cash_collected_paise", "upi_collected_paise", "upi_pending_paise", "outstanding_paise",
        )}, {"sales_paise": 50000, "cash_collected_paise": 25000, "upi_collected_paise": 20000,
             "upi_pending_paise": 20000, "outstanding_paise": 5000})
        self.assertEqual(self.post("/drafts", {"transcript": "Today sales ఎంత?"}).json()["data"], report)
        customer = self.client.get(f"{API}/customers/{self.ramesh['id']}").json()
        self.assertEqual(customer["outstanding_paise"], 5000)
        self.assertEqual(len(customer["recent_transactions"]), 2)
        self.assertEqual(self.count(audit), 2)
        self.assertEqual(self.count(ledger), 6)
        self.assertEqual(self.count(idempotency), 2)
        self.assertEqual(self.count(payments), 3)
        with self.app.state.engine.connect() as connection:
            for transaction_id in connection.scalars(select(transactions.c.id)):
                rows = connection.execute(select(ledger).where(ledger.c.transaction_id == transaction_id)).mappings()
                self.assertEqual(sum(row["amount_paise"] if row["side"] == "debit" else -row["amount_paise"]
                                     for row in rows), 0)

    def test_aliases_customer_scope_and_ambiguity(self):
        alias_path = f"/customers/{self.ramesh['id']}/aliases"
        self.assertEqual(self.post(alias_path, {"alias": "Mechanic", "confirmed": False}).status_code, 422)
        self.assertEqual(self.post(alias_path, {"alias": "Mechanic", "confirmed": True}).status_code, 201)
        alias_sale = self.draft("Mechanic bill ₹100 credit")
        self.assertEqual(alias_sale["customer_id"], self.ramesh["id"])
        duplicate = self.post("/customers", {"display_name": "Ramesh"}).json()
        ambiguous = self.draft("Ramesh bill ₹100 credit", "clarification_required")
        self.assertEqual({row["id"] for row in ambiguous["candidate_customers"]},
                         {self.ramesh["id"], duplicate["id"]})
        self.assertEqual(self.confirm(ambiguous, "ambiguous").json()["error"]["code"], "draft_not_ready")
        resolved = self.turn(ambiguous, customer_id=duplicate["id"])
        self.assertEqual(resolved["status"], "awaiting_confirmation")
        self.assertEqual(resolved["customer_id"], duplicate["id"])
        posted = self.confirm(resolved, "confirmed")
        self.assertEqual(posted.status_code, 201)
        foreign = TestClient(self.app)
        foreign.post(API + "/auth/demo", json={})
        self.assertEqual(foreign.get(API + f"/customers/{duplicate['id']}").status_code, 404)
        self.assertEqual(foreign.get(API + f"/drafts/{resolved['id']}").status_code, 404)
        self.assertEqual(foreign.get(API + f"/transactions/{posted.json()['transaction_id']}").status_code, 404)
        self.assertEqual(foreign.post(API + alias_path, json={"alias": "Other", "confirmed": True}).status_code, 404)
        self.assertEqual(self.confirm(resolved, "confirmed", client=foreign).status_code, 404)
        self.assertEqual(foreign.get(API + "/dashboard").json()["sales_paise"], 0)

    def test_cancel_queries_and_invalid_amounts_never_post(self):
        for text in ("Can you reduce the price?", "బియ్యం ధర ఎంత?", "₹100 కి ఇస్తారా?",
                     "आज बिक्री कितनी?", "save it"):
            with self.subTest(text=text):
                response = self.post("/drafts", {"transcript": text})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()["kind"], "inquiry")
        self.assertEqual(self.count(drafts), 0)
        for text in ("sale ₹100 cash or ₹150", "sale -₹10 cash", "sale ₹1.001 cash",
                     "sale ₹0 cash", "bill ₹500, ₹200 cash, ₹200 UPI", "bill 12,34 cash"):
            with self.subTest(text=text):
                invalid = self.draft(text, "clarification_required")
                self.assertEqual(self.confirm(invalid, "invalid").status_code, 409)
        draft = self.draft("बिल ₹१०० नकद")
        cancelled = self.post(f"/drafts/{draft['id']}/cancel", {"revision": draft["revision"]}).json()
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(self.confirm(cancelled, "cancelled").status_code, 409)
        self.assertEqual(self.count(transactions), 0)

    def test_concurrent_replay_and_repayment_cannot_double_post(self):
        sale = self.draft("Ramesh bill ₹100 credit")
        cookie = self.client.cookies.get("ledgr_session")

        def submit(draft, key):
            client = TestClient(self.app)
            client.cookies.set("ledgr_session", cookie)
            return self.confirm(draft, key, client=client)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: submit(sale, "same"), range(2)))
        self.assertEqual(sorted(response.status_code for response in results), [200, 201])
        self.assertEqual(results[0].json(), results[1].json())
        first = self.draft("Ramesh repayment ₹75 cash")
        second = self.draft("Ramesh repayment ₹75 cash")
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda item: submit(*item), [(first, "one"), (second, "two")]))
        self.assertEqual(sorted(response.status_code for response in results), [201, 409])
        self.assertEqual(next(response for response in results if response.status_code == 409).json()["error"]["code"],
                         "insufficient_receivable")
        self.assertEqual(self.client.get(API + "/dashboard").json()["outstanding_paise"], 2500)

    def test_customer_selection_does_not_clear_ambiguous_amount_correction(self):
        draft = self.draft("Ramesh bill ₹100 cash")
        unclear = self.turn(draft, transcript="Cash ₹50 or ₹75")
        selected = self.turn(unclear, customer_id=self.ramesh["id"])
        self.assertEqual(selected["status"], "clarification_required")
        self.assertEqual(self.confirm(selected, "ambiguous").status_code, 409)
        rejected = self.turn(selected, transcript="Cash ₹100 not ₹75")
        self.assertEqual(rejected["status"], "clarification_required")
        fixed = self.turn(rejected, transcript="Cash ₹100")
        self.assertEqual(self.confirm(fixed, "resolved").status_code, 201)

    def test_rollback_after_ledger_and_audit_write(self):
        draft = self.draft("sale ₹120 cash")
        with self.app.state.engine.begin() as connection:
            connection.exec_driver_sql("CREATE TRIGGER fail_key BEFORE INSERT ON idempotency_records "
                                       "BEGIN SELECT RAISE(ABORT, 'test failure'); END")
        with self.assertRaises(IntegrityError):
            self.confirm(draft, "retry")
        for table in (transactions, payments, ledger, audit, idempotency):
            self.assertEqual(self.count(table), 0)
        record = self.client.get(f"{API}/drafts/{draft['id']}").json()
        self.assertEqual(record["status"], "awaiting_confirmation")
        with self.app.state.engine.begin() as connection:
            connection.exec_driver_sql("DROP TRIGGER fail_key")
        self.assertEqual(self.confirm(draft, "retry").status_code, 201)
        with self.assertRaises(IntegrityError), self.app.state.engine.begin() as connection:
            connection.exec_driver_sql("UPDATE ledger_entries SET amount_paise = 1")

    def test_dashboard_ist_boundaries_and_restart(self):
        start, end = boundaries(date(2026, 11, 29), date(2026, 11, 29), "Asia/Kolkata")
        self.assertEqual(datetime.fromtimestamp(start, UTC), datetime(2026, 11, 28, 18, 30, tzinfo=UTC))
        self.assertEqual(end - start, 86400)
        sale = self.draft("sale ₹100 cash")
        with patch("app.accounting.now", return_value=start - 1):
            self.assertEqual(self.confirm(sale, "prior").status_code, 201)
        expense = self.draft("అద్దె ₹20 నగదు")
        with patch("app.accounting.now", return_value=start):
            self.assertEqual(self.confirm(expense, "expense").status_code, 201)
        cookie = self.client.cookies.get("ledgr_session")
        with TestClient(create_app(self.db)) as restarted:
            restarted.cookies.set("ledgr_session", cookie)
            data = restarted.get(API + "/dashboard", params={"from": "2026-11-29", "to": "2026-11-29"}).json()
            self.assertEqual((data["sales_paise"], data["expenses_paise"], data["net_cash_paise"]), (0, 2000, -2000))
            page = restarted.get(API + "/transactions", params={"method": "cash", "limit": 1}).json()
            self.assertEqual(page["items"][0]["kind"], "expense")
            later = restarted.get(API + "/transactions", params={"cursor": page["next_cursor"]}).json()
            self.assertEqual(later["items"][0]["kind"], "sale")
