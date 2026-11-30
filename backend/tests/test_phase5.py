from pathlib import Path
from datetime import UTC, datetime, timedelta
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import create_app


class Phase5Test(TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.client = self.enterContext(TestClient(create_app(Path(directory) / "phase5.sqlite3")))
        self.post("/auth/demo", {}, 201)

    def post(self, path, body, status, headers=None):
        response = self.client.post("/api/v1" + path, json=body, headers=headers)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def bill(self, transcript, key):
        draft = self.post("/drafts", {"transcript": transcript}, 201)
        return self.post(f"/drafts/{draft['id']}/confirm",
                         {"revision": draft["revision"], "approval": {"source": "button"}}, 201,
                         {"Idempotency-Key": key})

    def test_assistant_upi_and_all_time_expenses_are_read_only(self):
        self.bill("Sale 250 UPI", "sale")
        self.bill("Expense 60 cash", "expense")
        data = self.post("/drafts", {"transcript": "UPI payments"}, 200)
        self.assertEqual(data["intent"], "today_upi")
        self.assertEqual(data["data"]["upi_collected_paise"], 25000)
        self.assertEqual(data["data"]["upi_pending_paise"], 25000)
        total = self.post("/drafts", {"transcript": "कुल खर्च कितना?"}, 200)
        self.assertEqual(total["intent"], "all_time_expenses")
        self.assertEqual(total["data"]["expenses_paise"], 6000)
        self.assertEqual(total["speech"]["locale"], "hi-IN")
        self.assertEqual(len(self.client.get("/api/v1/transactions").json()["items"]), 2)

    def test_romanised_questions_and_spoken_split_share_the_real_ledger(self):
        self.bill("Ramesh bill rendu vandalu, vanda cash, vanda UPI", "mixed")
        for transcript, locale, field, amount in (
            ("Aaj ki bikri kitni?", "hi-IN", "sales_paise", 20000),
            ("Ivala nagadu entha?", "te-IN", "cash_collected_paise", 10000),
        ):
            result = self.post("/drafts", {"transcript": transcript}, 200)
            self.assertEqual(result["data"][field], amount)
            self.assertEqual(result["speech"]["locale"], locale)

    def test_spoken_report_preserves_negative_result_for_later_day_reversal(self):
        with patch("app.accounting.now", return_value=int((datetime.now(UTC) - timedelta(days=1)).timestamp())):
            sale = self.bill("Sale 200 cash", "yesterday")
        self.post(f"/transactions/{sale['transaction_id']}/reverse", {"approval": "reverse"}, 200,
                  {"Idempotency-Key": "today-reverse"})
        today = self.post("/drafts", {"transcript": "Today sales?"}, 200)
        self.assertEqual(today["data"]["sales_paise"], -20000)
        self.assertIn("minus 200 rupees", today["speech"]["text"])

    def test_reversal_requires_approval_and_posts_compensating_entries_once(self):
        sale = self.bill("Ramesh bill 500, 200 cash, 200 UPI, remaining credit", "sale")
        result = self.post("/drafts", {"transcript": "Reverse last transaction"}, 200)
        self.assertEqual(result["data"]["transactions"][0]["transaction_id"], sale["transaction_id"])
        path = f"/transactions/{sale['transaction_id']}/reverse"
        key = {"Idempotency-Key": "reverse-sale"}
        self.post(path, {}, 422, key)
        acted = self.post(path, {"approval": "reverse"}, 200, key)
        self.assertIn("reversed_at", acted)
        self.assertEqual(self.post(path, {"approval": "reverse"}, 200, key), acted)
        self.post(path, {"approval": "reverse"}, 409, {"Idempotency-Key": "another"})
        totals = self.client.get("/api/v1/dashboard").json()
        self.assertEqual([totals[name] for name in ("sales_paise", "cash_collected_paise", "upi_collected_paise",
                                                  "upi_pending_paise", "outstanding_paise")], [0] * 5)
        self.assertEqual(len(self.client.get("/api/v1/transactions").json()["items"]), 1)
        with self.client.app.state.engine.connect() as connection:
            rows = connection.exec_driver_sql(
                "SELECT account, SUM(CASE WHEN side='debit' THEN amount_paise ELSE -amount_paise END) "
                "FROM ledger_entries GROUP BY account").all()
            self.assertEqual([row[1] for row in rows], [0] * 4)

    def test_credit_reversal_refuses_negative_outstanding(self):
        sale = self.bill("Ramesh bill 100 credit", "credit")
        self.bill("Ramesh repayment 50 cash", "repayment")
        self.post(f"/transactions/{sale['transaction_id']}/reverse", {"approval": "reverse"}, 409,
                  {"Idempotency-Key": "reverse-credit"})
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["outstanding_paise"], 5000)

    def test_simulated_sms_matching_is_unique_and_preserves_pending_bank_status(self):
        for key in ("one", "two"):
            self.bill("Sale 250 UPI", key)
        time = datetime.now(UTC).isoformat()
        path = "/reconciliation/sms"
        sample = {"message": "INR 250.00 credited via UPI Ref TEST-123456", "received_at": time}
        ambiguous = self.post(path, sample, 201)
        self.assertEqual(ambiguous["status"], "ambiguous")
        self.post(path, sample, 409)
        payment = ambiguous["candidates"][0]["payment_id"]
        result = self.post(f"{path}/{ambiguous['id']}/match", {"payment_id": payment}, 200)
        self.assertEqual(result["status"], "simulated_match")
        another = self.post(path, {**sample, "message": "₹250 credited via UPI UTR TEST-543210"}, 201)
        self.assertNotEqual(another["payment_id"], payment)
        unmatched = self.post(path, {**sample, "message": "₹250 credited via UPI UTR TEST-999999"}, 201)
        self.assertEqual(unmatched["status"], "unmatched")
        self.post(f"{path}/{unmatched['id']}/match", {"payment_id": payment}, 409)
        self.post(path, {**sample, "message": "INR 250 debited Ref TEST-875321"}, 422)
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["upi_pending_paise"], 50000)

    def test_simulated_inbox_rejects_non_upi_and_missing_reference(self):
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        self.bill("Sale ₹250 UPI", "sms-unrelated")
        for message in (
            "INR 250 credited via NEFT Ref TEST-123456",
            "INR 250 credited via UPI reference number",
            "INR 250 credited via UPI",
            "INR 250 debited via UPI Ref TEST-123456",
        ):
            with self.subTest(message=message):
                self.post("/reconciliation/sms", {"message": message, "received_at": now}, 422)
        items = self.client.get("/api/v1/reconciliation/sms").json()["items"]
        self.assertEqual(items, [])
        evidence = self.post("/reconciliation/sms", {
            "message": "INR 250 credited via UPI Reference Number TEST-123456", "received_at": now,
        }, 201)
        self.assertEqual(evidence["status"], "simulated_match")
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["upi_pending_paise"], 25000)

    def test_phase5_mutations_and_reminder_selection_are_workspace_scoped(self):
        sale = self.bill("Ramesh bill 100 UPI", "sale")
        evidence = self.post("/reconciliation/sms", {
            "message": "₹100 credited via UPI UTR TEST-765432",
            "received_at": (datetime.now(UTC) - timedelta(hours=1)).isoformat(),
        }, 201)
        self.assertEqual(evidence["status"], "unmatched")
        self.assertEqual(evidence["candidates"], [])
        product = self.client.get("/api/v1/inventory").json()["items"][0]
        other = TestClient(self.client.app)
        self.assertEqual(other.post("/api/v1/auth/demo", json={}).status_code, 201)
        approval = {"Idempotency-Key": "scope-check"}
        self.assertEqual(other.post(f"/api/v1/transactions/{sale['transaction_id']}/reverse",
                                    json={"approval": "reverse"}, headers=approval).status_code, 404)
        self.assertEqual(other.get(f"/api/v1/inventory/{product['id']}/movements").status_code, 404)
        self.assertEqual(other.post(f"/api/v1/reconciliation/sms/{evidence['id']}/match",
                                    json={"payment_id": sale["transaction_id"]}).status_code, 404)
        self.assertEqual(other.post("/api/v1/drafts", json={
            "transcript": "Payment reminder", "query_customer_id": sale["customer_id"],
        }).status_code, 404)

    def test_inventory_voice_approval_sale_reversal_and_low_stock(self):
        inventory = "/api/v1/inventory"
        sugar = next(item for item in self.client.get(inventory).json()["items"] if item["display_name"] == "Sugar")
        path = f"/inventory/{sugar['id']}"
        response = self.client.put("/api/v1" + path + "/settings",
                                   json={"low_threshold": 300, "purchase_price_paise": 4, "unit_price_paise": 6})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotIn("items", response.json())
        preview = self.post("/drafts", {"transcript": "Add stock అర కిలో sugar"}, 200)
        self.assertEqual(preview["data"]["stock_adjustment"]["delta"], 500)
        self.assertEqual(self.client.get("/api/v1" + path + "/movements").json()["items"], [])
        self.post(path + "/movements", {"delta": 500}, 422, {"Idempotency-Key": "stock"})
        approval = {"delta": 500, "approval": "adjust_stock"}
        added = self.post(path + "/movements", approval, 200, {"Idempotency-Key": "stock"})
        self.assertEqual(self.post(path + "/movements", approval, 200, {"Idempotency-Key": "stock"}), added)
        sale = self.bill("పావు కిలో sugar అమ్మాను, 50 cash", "product-sale")
        low = self.post("/drafts", {"transcript": "Which products are low in stock?"}, 200)
        self.assertEqual(low["data"]["inventory"][0]["quantity"], 250)
        oversell = self.post("/drafts", {"transcript": "Sale half kilo sugar 50 cash"}, 201)
        self.post(f"/drafts/{oversell['id']}/confirm", {"revision": 1, "approval": {"source": "button"}}, 409,
                  {"Idempotency-Key": "oversell"})
        self.assertEqual(self.client.get("/api/v1/dashboard").json()["sales_paise"], 5000)
        self.post(f"/transactions/{sale['transaction_id']}/reverse", {"approval": "reverse"}, 200,
                  {"Idempotency-Key": "reverse-product"})
        movements = self.client.get("/api/v1" + path + "/movements").json()["items"]
        self.assertEqual({item["reason"]: item["delta"] for item in movements},
                         {"adjustment": 500, "sale": -250, "reversal": 250})

    def test_reminder_uses_current_credit_and_requires_an_eligible_customer(self):
        self.bill("Ramesh bill 100 credit", "credit")
        self.bill("Ramesh repayment 25 cash", "repayment")
        options = self.post("/drafts", {"transcript": "Payment reminder"}, 200)
        customer = options["candidate_customers"][0]
        result = self.post("/drafts", {"transcript": "Payment reminder", "query_customer_id": customer["id"]}, 200)
        self.assertIn("₹75", result["data"]["reminder_text"])
        self.assertEqual(result["data"]["customer"]["display_name"], "Ramesh")
        for locale, greeting in (("te-IN", "నమస్తే"), ("hi-IN", "नमस्ते")):
            reminder = self.post("/drafts", {"transcript": "Payment reminder Ramesh", "locale": locale}, 200)
            self.assertTrue(reminder["data"]["reminder_text"].startswith(greeting))
            self.assertIn("₹75", reminder["data"]["reminder_text"])
        zero = self.post("/drafts", {"transcript": "Payment reminder Suresh"}, 200)
        self.assertNotIn("data", zero)
        self.assertEqual(len(self.client.get("/api/v1/transactions").json()["items"]), 2)
