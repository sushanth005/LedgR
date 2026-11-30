from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from fastapi.testclient import TestClient

from app.main import create_app
from app.number_normalization import normalize_numbers

API = "/api/v1"


class NumberNormalizationTest(TestCase):
    def test_composed_cardinals_and_digits_in_supported_scripts(self):
        examples = {
            "hundred": "100", "Two hundred": "200", "five hundred and fifty": "550",
            "fifteen hundred": "1500", "two thousand five hundred": "2500",
            "one lakh": "100000", "two crore five lakh": "20500000", "twenty-five": "25",
            "వంద": "100", "రెండు వందలు": "200", "వెయ్యి": "1000", "నూట యాభై": "150",
            "vanda": "100", "rendu vandalu": "200", "rendu hundred": "200",
            "sau": "100", "do sau": "200", "दो सौ": "200", "पाँच सौ": "500", "डेढ़ सौ": "150",
            "एक लाख पाँच हज़ार": "105000", "rendu వేల five hundred": "2500",
            "₹१,२५,०००.२५": "₹1,25,000.25", "₹౨౦౦.౫౦": "₹200.50",
            "two hundred point five zero": "200.50", "twenty rupees and fifty paise": "20.50 rupees",
            "forty paise": "0.40 rupees", "పావు కిలో": "0.25 కిలో", "सवा किलो": "1.25 किलो",
            "half kg": "0.5 kg", "डेढ़ kilo": "1.5 kilo",
            "one and a half kilos": "1.5 kilos", "two and a half lakh": "250000",
            "1/2 kg": "0.5 kg", "రెండు point zero five rupees": "2.05 rupees",
        }
        for original, expected in examples.items():
            with self.subTest(original=original):
                result = normalize_numbers(original)
                self.assertEqual(result.original, original)
                self.assertEqual(result.text, expected)
                self.assertFalse(result.ambiguous)

    def test_malformed_compositions_are_ambiguous(self):
        for text in ("one lakh lakh", "hundred and three hundred", "five point one two three", "100-200",
                     "twenty rupees and two hundred paise"):
            with self.subTest(text=text):
                self.assertTrue(normalize_numbers(text).ambiguous)


class SpokenPreviewTest(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.client = self.enterContext(TestClient(create_app(Path(folder) / "spoken.sqlite3")))
        self.post("/auth/demo", {})

    def post(self, path, data, status=201, headers=None):
        response = self.client.post(API + path, json=data, headers=headers)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def draft(self, transcript, status="awaiting_confirmation"):
        result = self.post("/drafts", {"transcript": transcript})
        self.assertEqual(result["status"], status, result)
        return result

    def confirm(self, draft, key, status=201):
        return self.post(f"/drafts/{draft['id']}/confirm", {"revision": draft["revision"], "approval": {"source": "button"}},
                         status, {"Idempotency-Key": key})

    def test_01_shopping_and_trailing_tender_labels(self):
        result = self.draft("Two hundred shopping చేశాడు. Hundred cash ఇచ్చాడు. Hundred UPI చేశాడు.")
        self.assertEqual(result["intent"], "sale")
        self.assertEqual([result[name + "_paise"] for name in ("total", "cash", "upi", "credit")],
                         [20000, 10000, 10000, 0])
        self.assertEqual(self.client.get(API + "/transactions").json()["items"], [])

    def test_create_new_customer_from_spoken_bill(self):
        result = self.draft("ప్రియా billed five hundred, and paid two hundred in cash. The rest is ఉధార్.",
                            "clarification_required")
        self.assertEqual(result["suggested_customer_name"], "ప్రియా")
        self.assertEqual(self.client.get(API + "/customers?q=ప్రియా").json()["items"], [])
        path = f"/drafts/{result['id']}/turns"
        attached = self.post(path, {"revision": 1, "new_customer_name": "ప్రియా"}, 200)
        self.assertEqual((attached["revision"], attached["customer_name"], attached["status"]),
                         (2, "ప్రియా", "awaiting_confirmation"))
        self.post(path, {"revision": 1, "new_customer_name": "ప్రియా"}, 409)
        self.assertEqual(self.client.get(API + "/transactions").json()["items"], [])
        self.confirm(attached, "new-customer-bill")
        customer = self.client.get(API + f"/customers/{attached['customer_id']}").json()
        self.assertEqual(customer["outstanding_paise"], 30000)
        later = self.draft("ప్రియా bill one hundred cash")
        self.assertEqual(later["customer_id"], attached["customer_id"])

    def test_unnamed_sales_post_without_customer_records(self):
        for index, transcript in enumerate((
            "Bill five hundred rupees cash",
            "A customer billed five hundred and paid five hundred in cash",
            "Customer was billed five hundred and paid five hundred in cash",
            "Walk-in customer billed five hundred and paid five hundred via UPI",
            "Unknown customer billed five hundred and paid five hundred in cash",
        )):
            with self.subTest(transcript=transcript):
                draft = self.draft(transcript)
                self.assertIsNone(draft["customer_id"])
                self.assertNotIn("suggested_customer_name", draft)
                receipt = self.confirm(draft, f"walk-in-{index}")
                self.assertIsNone(receipt["customer_id"])
                self.assertEqual(receipt["total_paise"], 50000)
        self.assertEqual(len(self.client.get(API + "/customers").json()["items"]), 3)
        credit = self.draft("Walk-in customer billed five hundred, paid two hundred in cash, remaining credit",
                            "clarification_required")
        self.assertEqual(credit["clarification_code"], "customer_required")
        self.assertEqual(credit["credit_paise"], 30000)

    def test_new_customer_action_reuses_existing_match_and_accepts_spoken_followup(self):
        draft = self.draft("Bill five hundred, two hundred cash, remaining credit", "clarification_required")
        path = f"/drafts/{draft['id']}/turns"
        named = self.post(path, {"revision": 1, "transcript": "New customer Maya"}, 200)
        self.assertEqual(named["suggested_customer_name"], "Maya")
        linked = self.post(path, {"revision": 2, "new_customer_name": "రమేష్"}, 200)
        self.assertEqual(linked["customer_name"], "Ramesh")
        self.assertEqual(len(self.client.get(API + "/customers").json()["items"]), 3)

    def test_02_mixed_language_sale_and_remaining_credit(self):
        result = self.draft("రమేష్ bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్.")
        self.assertEqual((result["customer_name"], result["total_paise"], result["credit_paise"]),
                         ("Ramesh", 50000, 10000))

    def test_03_telugu_cash_receipt(self):
        result = self.draft("సురేష్ వెయ్యి రూపాయలు cash ఇచ్చాడు.")
        self.assertEqual((result["intent"], result["customer_name"], result["cash_paise"]),
                         ("sale", "Suresh", 100000))

    def test_04_spoken_total_does_not_assume_payment(self):
        result = self.draft("Ramesh bill five hundred rupees.", "clarification_required")
        self.assertEqual((result["total_paise"], result["cash_paise"], result["clarification_code"]),
                         (50000, 0, "payment_required"))
        self.assertEqual(self.confirm(result, "unresolved", 409)["error"]["code"], "draft_not_ready")

    def test_05_hindi_tenders_derive_total_and_disclose_it(self):
        result = self.draft("दो सौ cash और तीन सौ UPI.")
        self.assertEqual((result["cash_paise"], result["upi_paise"], result["total_paise"]),
                         (20000, 30000, 50000))
        self.assertTrue(result["total_inferred"])
        updated = self.post(f"/drafts/{result['id']}/turns",
                            {"revision": 1, "transcript": "UPI two hundred"}, 200)
        self.assertEqual((updated["revision"], updated["total_paise"]), (2, 40000))
        self.assertEqual(self.confirm(result, "stale", 409)["error"]["code"], "stale_draft")

    def test_06_cash_correction_prefers_the_replacement_amount(self):
        result = self.draft("Ramesh bill ₹500, cash ₹300, UPI ₹200, remaining credit")
        updated = self.post(f"/drafts/{result['id']}/turns",
                            {"revision": 1, "transcript": "Cash three hundred కాదు, two hundred."}, 200)
        self.assertEqual((updated["cash_paise"], updated["upi_paise"], updated["credit_paise"]),
                         (20000, 20000, 10000))
        changed = self.post(f"/drafts/{result['id']}/turns",
                            {"revision": 2, "transcript": "Cash two hundred కాదు. Three hundred."}, 200)
        self.assertEqual((changed["cash_paise"], changed["credit_paise"]), (30000, 0))

    def test_07_regional_quantity_without_price(self):
        result = self.draft("పావు కిలో sugar అమ్మాను.", "clarification_required")
        self.assertEqual((result["product"]["quantity"], result["total_paise"], result["clarification_code"]),
                         (250, None, "amount_required"))

    def test_08_old_balance_cash_is_repayment_not_sales(self):
        credit = self.draft("Ramesh bill two hundred credit")
        self.confirm(credit, "seed-credit")
        result = self.draft("రమేష్ old balance లో hundred cash ఇచ్చాడు.")
        self.assertEqual((result["intent"], result["cash_paise"]), ("repayment", 10000))
        self.confirm(result, "settlement")
        dashboard = self.client.get(API + "/dashboard").json()
        self.assertEqual((dashboard["sales_paise"], dashboard["outstanding_paise"]), (20000, 10000))

    def test_09_catalog_price_question_is_read_only(self):
        result = self.post("/drafts", {"transcript": "Sugar price hundred rupees ఆ?"}, 200)
        self.assertEqual((result["kind"], result["intent"]), ("inquiry", "product_price"))
        self.assertEqual(self.client.get(API + "/transactions").json()["items"], [])

    def test_10_fifteen_hundred_with_remaining_credit_requires_customer(self):
        result = self.draft("Fifteen hundred bill, five hundred cash, remaining credit.", "clarification_required")
        self.assertEqual((result["total_paise"], result["cash_paise"], result["credit_paise"]),
                         (150000, 50000, 100000))
        self.assertEqual(result["clarification_code"], "customer_required")

    def test_billed_and_paid_in_cash_with_remaining_credit(self):
        result = self.draft("రమేష్ billed five hundred, and he paid two hundred in cash. The rest is ఉధార్.")
        self.assertEqual((result["intent"], result["customer_name"], result["total_paise"], result["cash_paise"],
                          result["upi_paise"], result["credit_paise"]), ("sale", "Ramesh", 50000, 20000, 0, 30000))
        unknown = self.draft("అభిరామ్ billed five hundred, and he paid two hundred in cash. The rest is ఉధార్.",
                             "clarification_required")
        self.assertEqual(unknown["clarification_code"], "customer_required")
        self.assertEqual(unknown["credit_paise"], 30000)
        self.assertEqual(self.confirm(unknown, "unknown", 409)["error"]["code"], "draft_not_ready")
        self.assertEqual(self.client.get(API + "/transactions").json()["items"], [])

    def test_explicit_metadata_and_quantity_do_not_supply_amounts(self):
        result = self.draft("Sale 1 kg Sugar, phone 9876543210, ref AB1234, on 29/11/2026, cash twenty rupees.")
        self.assertEqual((result["cash_paise"], result["product"]["quantity"]), (2000, 1000))
        result = self.draft("Sale Sugar 2 kg, UPI ref 12345689", "clarification_required")
        self.assertIsNone(result["total_paise"])
        self.assertEqual(result["upi_paise"], 0)
        self.draft("Sale 9876543210 cash", "clarification_required")
        for phrase, quantity in (("Sale 1/2 kg Sugar cash", 500), ("Sale one and a half kg Sugar cash", 1500),
                                 ("Sale 1,000 g Sugar cash", 1000)):
            with self.subTest(phrase=phrase):
                result = self.draft(phrase, "clarification_required")
                self.assertEqual(result["product"]["quantity"], quantity)
                self.assertIsNone(result["total_paise"])
        dated = self.draft("Sale five hundred cash on twenty nine November 2026")
        self.assertEqual(dated["cash_paise"], 50000)

    def test_word_and_digit_amounts_and_ambiguous_intent(self):
        for phrase, expected in (
            ("bill ₹१,२५,०००.२५ cash", 12500025),
            ("bill ₹౨౦౦.౫౦ cash", 20050),
            ("Ramesh bill do sau point fifty rupees cash", 20050),
            ("Ramesh bill twenty rupees and fifty paise cash", 2050),
            ("rendu vandalu bill అయ్యింది. online పంపించాడు two hundred.", 20000),
        ):
            with self.subTest(phrase=phrase):
                self.assertEqual(self.draft(phrase)["total_paise"], expected)
        for phrase in ("sale one hundred or two hundred cash", "sale negative five hundred cash",
                       "sale five point one two three cash", "sale two hundred cash and three hundred cash",
                       "sale hundreds cash", "Ramesh bill half cash", "Ramesh bill 100 cash 100 credit"):
            with self.subTest(phrase=phrase):
                result = self.draft(phrase, "clarification_required")
                self.assertEqual(self.confirm(result, "ambiguous", 409)["error"]["code"], "draft_not_ready")
        for text in ("can you reduce the price to five hundred", "we might go shopping tomorrow",
                     "I will pay two hundred cash and three hundred UPI"):
            self.assertEqual(self.post("/drafts", {"transcript": text}, 200)["kind"], "inquiry")
        receipt = self.post("/drafts", {"transcript": "Payment received from Ramesh, two hundred cash"}, 200)
        self.assertIn("new sale or for an old balance", receipt["message"])
