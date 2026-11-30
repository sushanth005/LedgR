from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.auth import HASH_SLOTS
from app.catalog import extract_quantity
from app.number_normalization import normalize_numbers
from app.main import create_app
from app.schema import transactions


class SubmissionAuditTest(TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "audit.sqlite3"
        self.client = self.enterContext(TestClient(create_app(self.path)))
        self.demo = self.post("/auth/demo", {}, 201)

    def post(self, path, body, status, **kwargs):
        response = self.client.post("/api/v1" + path, json=body, **kwargs)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def draft(self, transcript, status=201):
        return self.post("/drafts", {"transcript": transcript}, status)

    def turn(self, draft, text):
        return self.post(f"/drafts/{draft['id']}/turns",
                         {"revision": draft["revision"], "transcript": text}, 200)

    def get(self, path):
        response = self.client.get("/api/v1" + path)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_dictation_punctuation_and_approval(self):
        unclear = self.draft("Ramesh bill ₹500, ₹200 cash?")
        self.assertEqual(unclear["clarification_code"], "invalid_split")
        ready = self.draft("Ramesh bill ₹500 cash?")
        self.assertEqual(ready["status"], "awaiting_confirmation")
        body = {"revision": ready["revision"], "approval": {"source": "transcript", "text": "Confirm?"}}
        path = f"/drafts/{ready['id']}/confirm"
        self.post(path, body, 422, headers={"Idempotency-Key": "audit-question"})
        self.assertEqual(self.get("/transactions")["items"], [])
        body["approval"]["text"] = "Confirm."
        self.post(path, body, 201, headers={"Idempotency-Key": "audit-approval"})
        self.assertEqual(self.draft("What is the price of sugar?", 200)["intent"], "product_price")

    def test_product_brief_flagship_exact_transcripts(self):
        draft = self.draft("రమేష్ అన్న, bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్.")
        self.assertEqual((draft["cash_paise"], draft["upi_paise"], draft["credit_paise"]), (20000, 20000, 10000))
        self.assertEqual(self.get("/transactions")["items"], [])
        revised = self.turn(draft, "Cash two hundred fifty చెయ్యి.")
        self.assertEqual(revised["revision"], draft["revision"] + 1)
        self.assertEqual((revised["cash_paise"], revised["upi_paise"], revised["credit_paise"]), (25000, 20000, 5000))
        self.post(f"/drafts/{revised['id']}/confirm",
                  {"revision": revised["revision"], "approval": {"source": "transcript", "text": "సరే, save చెయ్యి."}},
                  201, headers={"Idempotency-Key": "exact-brief-sale"})
        repayment = self.draft("రమేష్ old balance లో twenty rupees cash ఇచ్చాడు.")
        self.assertEqual((repayment["intent"], repayment["cash_paise"]), ("repayment", 2000))
        self.post(f"/drafts/{repayment['id']}/confirm",
                  {"revision": repayment["revision"], "approval": {"source": "button"}},
                  201, headers={"Idempotency-Key": "exact-brief-repayment"})
        dashboard = self.get("/dashboard")
        self.assertEqual((dashboard["sales_paise"], dashboard["cash_collected_paise"],
                          dashboard["upi_collected_paise"], dashboard["outstanding_paise"]),
                         (50000, 27000, 20000, 3000))

        inquiry = self.draft("Today sales ఎంత?", 200)
        self.assertEqual(inquiry["data"]["sales_paise"], 50000)
        self.assertEqual(len(self.get("/transactions")["items"]), 2)

    def test_additional_regional_sale_and_quantity_wording(self):
        for text in (
            "రమేష్ ఐదు వందల సరుకులు తీసుకున్నాడు.",
            "Ramesh ne paanch sau ka samaan liya.",
            "रमेश ने पाँच सौ का सामान लिया।",
        ):
            with self.subTest(text=text):
                result = self.draft(text)
                self.assertEqual((result["intent"], result["total_paise"]), ("sale", 50000))
                self.assertEqual(result["status"], "clarification_required")
        result = self.draft("ముప్పావు కిలో చక్కెర అమ్మాను, ₹60 నగదు")
        self.assertEqual(result["product"]["quantity"], 750)
        result = self.post("/products", {"display_name": "Eggs", "unit": "count"}, 201)
        sale = self.draft("Sold two dozen Eggs for ₹120 cash")
        self.assertEqual(sale["product"]["quantity"], 24)

    def test_regional_quantity_matrix_and_non_transactional_statements(self):
        for phrase, amount, unit in (
            ("పావు కిలో", 250, "g"), ("అర కిలో", 500, "g"), ("ముప్పావు కిలో", 750, "g"),
            ("డేఢ్ కిలో", 1500, "g"), ("Quarter litre", 250, "ml"), ("Half litre", 500, "ml"),
            ("One dozen", 12, "count"),
        ):
            with self.subTest(phrase=phrase):
                quantity, _, issue = extract_quantity(normalize_numbers(phrase).text)
                self.assertEqual(quantity, {"quantity": amount, "unit": unit})
                self.assertFalse(issue)
        for text in ("Sugar price ఎంత?", "₹100 కి ఇస్తారా?", "Can you reduce the price?",
                     "Ramesh ఎంత ఇవ్వాలి?", "I might purchase this tomorrow."):
            with self.subTest(text=text):
                self.assertEqual(self.draft(text, 200)["kind"], "inquiry")
        self.assertEqual(self.get("/transactions")["items"], [])

    def test_advance_is_never_misclassified_as_a_sale_or_repayment(self):
        for text in ("Ramesh advance ₹500 cash ఇచ్చాడు.", "Ramesh bill advance ₹500 cash",
                     "Ramesh old balance prepayment ₹500 cash"):
            with self.subTest(text=text):
                result = self.draft(text, 200)
                self.assertEqual(result["intent"], "advance_unavailable")
        self.assertEqual(self.get("/transactions")["items"], [])

    def test_credit_clarification_and_tender_switch(self):
        pending = self.draft("Ramesh bill ₹500, ₹200 cash, credit")
        for correction in ("credit ₹300", "remaining credit"):
            reviewed = self.turn(pending if correction == "credit ₹300" else
                                 self.draft("Ramesh bill ₹500, ₹200 cash, credit"), correction)
            self.assertEqual((reviewed["status"], reviewed["credit_paise"]), ("awaiting_confirmation", 30000))
        pending = self.draft("Ramesh bill ₹500 cash")
        revised = self.turn(pending, "UPI ₹500?")
        self.assertEqual((revised["cash_paise"], revised["upi_paise"]), (0, 50000))
        restored = self.turn(revised, "cash ₹500")
        self.assertEqual((restored["cash_paise"], restored["upi_paise"]), (50000, 0))

    def test_regional_units_expenses_names_and_history(self):
        self.assertEqual(self.draft("Electricity bill ₹100 cash")["intent"], "expense")
        named = self.draft("అభిరామ్, billed five hundred, two hundred cash, remaining credit")
        self.assertEqual(named["suggested_customer_name"], "అభిరామ్")
        sale = self.draft("రెండు కిలోల చక్కెర అమ్మాను, ₹100 నగదు")
        self.assertEqual((sale["product"]["quantity"], sale["total_paise"]), (2000, 10000))
        packets = self.draft("Sold 2 packets sugar for ₹50 cash")
        self.assertEqual((packets["clarification_code"], packets["total_paise"]), ("product_quantity", 5000))
        history = self.draft("Show transaction history", 200)
        self.assertEqual(len(history["candidate_customers"]), 3)

    def test_sample_demo_and_reset(self):
        seeded = self.post("/auth/demo", {"sample_data": True}, 201)
        self.assertEqual(len(self.get("/transactions")["items"]), 3)
        self.assertEqual(self.get("/dashboard")["outstanding_paise"], 7500)
        self.assertEqual(next(item["quantity"] for item in self.get("/inventory")["items"] if item["display_name"] == "Sugar"), 1000)
        evidence = self.get("/reconciliation/sms")["items"][0]
        self.assertEqual((evidence["source"], len(evidence["candidates"])), ("simulated_sms", 1))
        self.post("/auth/demo/reset", {}, 422)
        fresh = self.post("/auth/demo/reset", {"approval": "reset_demo"}, 201)
        self.assertNotEqual(fresh["business_id"], seeded["business_id"])
        self.assertEqual(self.get("/transactions")["items"], [])
        with self.client.app.state.engine.connect() as connection:
            self.assertEqual(len(connection.execute(transactions.select()).all()), 3)

    def test_customer_rename_keeps_balance_and_inventory_search_is_scoped(self):
        self.post("/auth/demo", {"sample_data": True}, 201)
        ramesh = self.get("/customers?q=Ramesh")["items"][0]
        url = "/api/v1/customers/" + ramesh["id"]
        conflict = self.client.put(url, json={"display_name": "సురేష్"})
        self.assertEqual(conflict.status_code, 409)
        renamed = self.client.put(url, json={"display_name": "Ramesh Kumar"})
        self.assertEqual(renamed.status_code, 200, renamed.text)
        self.assertEqual((renamed.json()["display_name"], renamed.json()["outstanding_paise"]),
                         ("Ramesh Kumar", 7500))
        self.assertEqual(self.get("/customers?q=రమేష్")["items"][0]["id"], ramesh["id"])
        self.assertEqual(len(self.get("/customers/" + ramesh["id"])["recent_transactions"]), 2)

        self.post("/products", {"display_name": "Tea", "unit": "g", "aliases": ["చాయ్"]}, 201)
        self.assertEqual([row["display_name"] for row in self.get("/inventory?q=చాయ్")["items"]], ["Tea"])
        self.post("/auth/demo", {}, 201)
        self.assertEqual(self.get("/inventory?q=చాయ్")["items"], [])
        self.assertEqual(self.client.put(url, json={"display_name": "Wrong workspace"}).status_code, 404)

    def test_profile_and_export_are_scoped(self):
        self.post("/auth/demo", {"sample_data": True}, 201)
        profile = self.client.put("/api/v1/workspace/profile",
                                  json={"business_name": "Patel Kirana", "locale": "hi"})
        self.assertEqual(profile.status_code, 200, profile.text)
        self.assertEqual(self.get("/auth/session")["locale"], "hi")
        response = self.client.get("/api/v1/workspace/export")
        self.assertIn("attachment", response.headers["Content-Disposition"])
        export = response.json()
        self.assertEqual(export["workspace"]["business_name"], "Patel Kirana")
        data = export["data"]
        self.assertEqual(len(data["transactions"]), 3)
        self.assertNotIn("voice_drafts", data)
        self.assertNotIn("sessions", data)
        self.assertNotIn("source_draft_id", data["transactions"][0])
        self.post("/auth/demo", {}, 201)
        self.assertEqual(self.get("/workspace/export")["data"]["ledger_entries"], [])
        duplicate = self.post("/products", {"display_name": "sUGAR", "unit": "g"}, 409)
        self.assertEqual(duplicate["error"]["code"], "product_name_in_use")

    def test_restart_preserves_complete_sample_workspace_and_draft(self):
        self.post("/auth/demo", {"sample_data": True}, 201)
        pending = self.draft("Ramesh bill ₹50 cash")
        before = self.get("/workspace/export")["data"]
        for table in ("transactions", "payments", "ledger_entries", "audit_events", "stock_movements",
                      "customer_aliases", "product_names", "simulated_sms_evidence"):
            self.assertTrue(before[table], table)
        scope = self.get("/auth/session")
        with TestClient(create_app(self.path), cookies=dict(self.client.cookies)) as restarted:
            def get(path):
                response = restarted.get("/api/v1" + path)
                self.assertEqual(response.status_code, 200, response.text)
                return response.json()
            self.assertEqual(get("/workspace/export")["data"], before)
            self.assertEqual(get("/auth/session"), scope)
            self.assertEqual(get("/drafts/" + pending["id"]), pending)

    def test_canonical_https_origin_and_auth_backpressure(self):
        with patch.dict("os.environ", {"LEDGR_PUBLIC_ORIGIN": "https://shop.example"}):
            with TestClient(create_app(self.path)) as proxy:
                response = proxy.post("/api/v1/auth/demo", json={}, headers={"Origin": "https://shop.example"})
                self.assertEqual(response.status_code, 201)
                self.assertIn("; Secure", response.headers["Set-Cookie"])
                response = proxy.post("/api/v1/auth/demo", json={}, headers={
                    "Origin": "https://other.example", "X-Forwarded-Proto": "https",
                })
                self.assertEqual(response.status_code, 403)
        with HASH_SLOTS:
            result = self.post("/auth/login", {"email": "user@example.test", "password": "wrongpass"}, 503)
        self.assertEqual(result["error"]["code"], "authentication_busy")
        self.post("/auth/login", {"email": "user@example.test", "password": "wrongpass"}, 401)
