from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError

from app.auth import create_business
from app.common import digest, uid
from app.database import make_engine, write
from app.main import create_app
from app.product_schema import transaction_products
from app.schema import drafts, ledger, sessions, transactions

API = "/api/v1"


class VoiceTest(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.app = create_app(Path(folder) / "voice.sqlite3")
        self.client = self.enterContext(TestClient(self.app))
        self.post("/auth/demo", {}, 201)

    def post(self, path, body, status, **kwargs):
        response = self.client.post(API + path, json=body, **kwargs)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def draft(self, transcript, status="awaiting_confirmation", **kwargs):
        result = self.post("/drafts", {"transcript": transcript, **kwargs}, 201)
        self.assertEqual(result["status"], status, result)
        return result

    def turn(self, record, **body):
        return self.post(f"/drafts/{record['id']}/turns", {"revision": record["revision"], **body}, 200)

    def confirm(self, record, key, status=201, **approval):
        return self.post(f"/drafts/{record['id']}/confirm",
                         {"revision": record["revision"], "approval": approval or {"source": "button"}},
                         status, headers={"Idempotency-Key": key})

    def count(self, table):
        with self.app.state.engine.connect() as connection:
            return connection.scalar(select(func.count()).select_from(table))

    def test_telugu_product_quantity_and_immutable_confirmation(self):
        draft = self.draft("పావు కిలో చక్కెర అమ్మాను, ₹20 నగదు")
        self.assertEqual(draft["speech"]["locale"], "te-IN")
        self.assertIn("20", draft["speech"]["text"])
        self.assertEqual(draft["total_paise"], 2000)
        self.assertEqual(draft["product"]["quantity"], 250)
        self.assertEqual(draft["product"]["display_name"], "Sugar")
        self.assertEqual(self.count(transaction_products), 0)
        corrected = self.turn(draft, transcript="అర కిలో")
        self.assertEqual(corrected["product"]["quantity"], 500)
        self.assertEqual(self.confirm(draft, "stale", 409)["error"]["code"], "stale_draft")
        receipt = self.confirm(corrected, "product", source="transcript", text="సేవ్ చేయి")
        self.assertEqual(receipt["product"]["quantity"], 500)
        self.assertEqual(receipt["speech"]["locale"], "te-IN")
        self.assertEqual(receipt, self.confirm(corrected, "product", 200, source="transcript", text="సేవ్ చేయి"))
        history = self.client.get(API + "/transactions/" + receipt["transaction_id"]).json()
        self.assertEqual(history["product"], receipt["product"])
        self.assertEqual(self.count(transaction_products), 1)
        with self.assertRaises(IntegrityError), self.app.state.engine.begin() as connection:
            connection.exec_driver_sql("UPDATE transaction_products SET quantity = 1")

    def test_repair_unknown_product_unit_and_amount_without_catalog_price(self):
        draft = self.draft("पाव किलो चीनी बेची नकद", "clarification_required")
        self.assertEqual(draft["clarification_code"], "amount_required")
        self.assertIsNone(draft["total_paise"])
        self.assertEqual(draft["product"]["quantity"], 250)
        self.assertEqual(draft["speech"]["locale"], "hi-IN")
        draft = self.turn(draft, transcript="२५")
        self.assertEqual((draft["total_paise"], draft["cash_paise"]), (2500, 2500))
        draft = self.turn(draft, transcript="कुल ₹३०")
        self.assertEqual(draft["cash_paise"], 3000)
        draft = self.turn(draft, transcript="2 pieces")
        self.assertEqual(draft["clarification_code"], "product_quantity")
        self.assertEqual(self.confirm(draft, "wrong-unit", 409)["error"]["code"], "draft_not_ready")
        draft = self.turn(draft, transcript="1 किलो")
        self.assertEqual(draft["product"]["quantity"], 1000)
        self.assertEqual(self.confirm(draft, "fixed")["total_paise"], 3000)
        unknown = self.draft("sale product flour 1 kg ₹80 cash", "clarification_required")
        self.assertEqual(unknown["clarification_code"], "product_required")

    def test_product_ambiguity_scope_and_price_question(self):
        first = self.post("/products", {"display_name": "Ground Coffee", "unit": "g", "aliases": ["coffee"]}, 201)
        second = self.post("/products", {"display_name": "Coffee Beans", "unit": "g",
                                        "unit_price_paise": 130, "aliases": ["coffee"]}, 201)
        draft = self.draft("sale coffee 100 g ₹150 cash", "clarification_required")
        self.assertEqual({product["id"] for product in draft["candidate_products"]}, {first["id"], second["id"]})
        query = self.post("/drafts", {"transcript": "How much is the price of coffee?"}, 200)
        self.assertEqual(len(query["candidate_products"]), 2)
        chosen = self.post("/drafts", {"transcript": "What is the product price?",
                                      "query_product_id": second["id"]}, 200)
        self.assertEqual(chosen["data"]["product"]["id"], second["id"])
        price = self.post("/drafts", {"transcript": "Coffee Beans price?", "locale": "hi"}, 200)
        self.assertEqual(price["data"]["product"]["unit_price_paise"], 130)
        self.assertEqual(price["speech"]["locale"], "hi-IN")
        foreign = TestClient(self.app)
        foreign.post(API + "/auth/demo", json={})
        other = foreign.post(API + "/products", json={"display_name": "Private Catalog", "unit": "count"}).json()
        self.post("/drafts", {"transcript": "What is the product price?", "query_product_id": other["id"]}, 404)
        self.post("/drafts", {"transcript": "Sale ₹50 cash", "query_product_id": second["id"]}, 422)
        self.post(f"/drafts/{draft['id']}/turns", {"revision": 1, "product_id": other["id"]}, 404)
        draft = self.turn(draft, product_id=second["id"])
        self.assertEqual(draft["product"]["quantity"], 100)
        self.assertEqual(self.confirm(draft, "coffee")["product"]["id"], second["id"])
        self.assertEqual(foreign.get(API + "/products", params={"q": "coffee"}).json(), {"items": []})

    def test_read_only_queries_restatement_and_voice_cancellation(self):
        draft = self.draft("Ramesh bill ₹100 or ₹150 cash", "clarification_required")
        fixed = self.turn(draft, replace=True, transcript="Ramesh bill ₹150, ₹100 cash, ₹50 credit")
        self.assertEqual(fixed["status"], "awaiting_confirmation")
        self.confirm(fixed, "sale")
        next_draft = self.draft("sale Sugar 1 kg ₹80 cash")
        query = self.turn(next_draft, transcript="రమేష్ ఎంత ఇవ్వాలి?")
        self.assertEqual(query["draft"]["revision"], next_draft["revision"])
        self.assertEqual(query["data"]["customer"]["outstanding_paise"], 5000)
        self.assertEqual(query["speech"]["locale"], "te-IN")
        self.assertEqual(self.count(transactions), 1)
        attempts = self.post(f"/drafts/{next_draft['id']}/turns",
                             {"revision": 1, "transcript": "Save it"}, 422)
        self.assertEqual(attempts["error"]["code"], "explicit_confirmation_required")
        cancelled = self.turn(next_draft, transcript="रद्द करो")
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(self.confirm(cancelled, "cancelled", 409)["error"]["code"], "terminal_draft")
        for transcript, intent, field, expected in (
            ("Who has the highest pending credit?", "highest_credit", "outstanding_paise", 5000),
            ("कितना नकद आज?", "today_cash", "cash_collected_paise", 10000),
            ("Today sales ఎంత?", "today_sales", "sales_paise", 15000),
            ("This week expenses कितनी?", "this_week_expenses", "expenses_paise", 0),
        ):
            with self.subTest(transcript=transcript):
                result = self.post("/drafts", {"transcript": transcript}, 200)
                self.assertEqual(result["intent"], intent)
                self.assertEqual(result["data"][field], expected)
        history = self.post("/drafts", {"transcript": "Show Ramesh's transaction history"}, 200)
        self.assertEqual(len(history["data"]["transactions"]), 1)
        unresolved = self.post("/drafts", {"transcript": "How much does Unknown owe?"}, 200)
        self.assertEqual(unresolved["candidate_customers"], [])
        self.assertEqual(self.count(drafts), 2)
        self.assertEqual(self.count(ledger), 3)

    def test_hindi_split_remainder_and_product_ranking(self):
        draft = self.draft("रमेश बिल ₹५००, ₹२०० नकद, ₹२०० यूपीआई, बाकी उधार")
        self.assertEqual(draft["credit_paise"], 10000)
        self.assertEqual(draft["customer_name"], "Ramesh")
        self.assertIn("100", draft["speech"]["text"])
        self.confirm(draft, "hindi", source="transcript", text="हाँ सेव करो")
        sale = self.draft("sale 1 kg Rice ₹80 cash")
        self.confirm(sale, "rice")
        ranking = self.post("/drafts", {"transcript": "Which are my top-selling products today?"}, 200)
        self.assertEqual(ranking["data"]["products"][0]["sales_paise"], 8000)
        self.assertEqual(ranking["data"]["products"][0]["quantity"], 1000)
        stock = self.post("/drafts", {"transcript": "Which products are low in stock?"}, 200)
        self.assertEqual(stock["intent"], "low_stock")
        self.assertEqual(stock["data"]["inventory"], [])

    def test_malformed_amount_and_multiple_intents_require_clarification(self):
        for transcript in ("sale ₹100 cash ₹0.5.5", "sale ₹100, expense ₹100 cash", "sale $100 cash"):
            with self.subTest(transcript=transcript):
                draft = self.draft(transcript, "clarification_required")
                self.assertEqual(self.confirm(draft, "malformed", 409)["error"]["code"], "draft_not_ready")
        self.assertEqual(self.count(transactions), 0)

    def test_repayment_correction_preserves_the_other_payment_leg(self):
        sale = self.draft("Ramesh bill ₹100 credit")
        self.confirm(sale, "credit-sale")
        original = self.draft("Ramesh repayment total ₹80, cash ₹50, UPI ₹30")
        changed = self.turn(original, transcript="Cash ₹40")
        self.assertEqual((changed["cash_paise"], changed["upi_paise"]), (4000, 3000))
        self.assertEqual(changed["clarification_code"], "invalid_split")
        changed = self.turn(changed, transcript="Total ₹70")
        repayment = self.confirm(changed, "split-repayment")
        self.assertEqual([leg["amount_paise"] for leg in repayment["payments"]], [4000, 3000])
        summary = self.client.get(API + "/dashboard").json()
        self.assertEqual((summary["sales_paise"], summary["outstanding_paise"]), (10000, 3000))

    def test_product_commit_rolls_back_and_expired_draft_cannot_commit(self):
        draft = self.draft("sale 1 kg Sugar ₹50 cash")
        with self.app.state.engine.begin() as connection:
            connection.exec_driver_sql("CREATE TRIGGER forced_product_rollback BEFORE INSERT ON idempotency_records "
                                       "BEGIN SELECT RAISE(ABORT, 'fixture rollback'); END")
        with self.assertRaises(IntegrityError):
            self.confirm(draft, "rollback")
        self.assertEqual(self.count(transaction_products), 0)
        self.assertEqual(self.count(ledger), 0)
        with patch("app.draft_api.now", return_value=2**40):
            view = self.client.get(API + f"/drafts/{draft['id']}").json()
            self.assertEqual(view["status"], "expired")
            self.assertEqual(self.confirm(draft, "expired", 409)["error"]["code"], "terminal_draft")


class UpgradeTest(TestCase):
    def test_revision_0001_workspace_and_legacy_draft_survive_upgrade(self):
        folder = self.enterContext(TemporaryDirectory())
        path = Path(folder) / "legacy.sqlite3"
        engine = make_engine(path)
        with write(engine) as connection:
            config = Config()
            config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
            config.attributes["connection"] = connection
            command.upgrade(config, "0001")
            business = create_business(connection, "Legacy Store", "retail", "en", True)
            draft_id, token = uid(), "a" * 43
            connection.execute(insert(sessions).values(
                token_digest=digest(token), business_id=business["id"], user_id=None,
                expires_at=2**31, created_at=0,
            ))
            connection.execute(insert(drafts).values(
                id=draft_id, business_id=business["id"], revision=1, status="awaiting_confirmation",
                payload={"interpretation": {"intent": "sale"}, "preview": {
                    "intent": "sale", "total_paise": 1000, "cash_paise": 1000, "upi_paise": 0,
                    "credit_paise": 0, "clarification": None,
                }},
                expires_at=2**31, created_at=0, updated_at=0,
            ))
        engine.dispose()
        app = create_app(path)
        with TestClient(app) as client:
            self.assertEqual(client.get("/api/health").status_code, 200)
            client.cookies.set("ledgr_session", token)
            view = client.get(API + f"/drafts/{draft_id}").json()
            self.assertEqual(view["status"], "awaiting_confirmation")
            self.assertEqual(view["speech"]["locale"], "en-IN")
            response = client.post(API + f"/drafts/{draft_id}/confirm",
                                   json={"revision": 1, "approval": {"source": "button"}},
                                   headers={"Idempotency-Key": "legacy-confirm"})
            self.assertEqual(response.status_code, 201, response.text)
            self.assertEqual(response.json()["total_paise"], 1000)
            with app.state.engine.connect() as connection:
                self.assertEqual(connection.scalar(select(drafts.c.id)), draft_id)
                self.assertEqual(connection.scalar(select(func.count()).select_from(transaction_products)), 0)
