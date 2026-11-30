"""Run the browser-to-SQLite acceptance flow against a keyless Compose instance."""
import argparse
import re

from playwright.sync_api import expect, sync_playwright


parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:3000")
parser.add_argument("--channel", help="Use an installed Chromium channel, for example msedge")
parser.add_argument("--restart", action="store_true", help="Recreate the explicitly isolated test project")
parser.add_argument("--baseline", action="store_true", help="Reproduce the lost transcript defect only")
args = parser.parse_args()
base = args.url.rstrip("/")
if args.restart and base != "http://127.0.0.1:3031":
    parser.error("--restart only supports the isolated ledgr-phase4-e2e project on port 3031")

DRAFT = re.compile(r"/api/v1/drafts$")
DRAFT_GET = re.compile(r"/api/v1/drafts/[^/]+$")
CONFIRM = re.compile(r"/api/v1/drafts/[^/]+/confirm$")
TTS_FIXTURE = """(() => {
  window.testUtterances = [];
  window.testSpeechVoices = [
    {lang: "te-IN", name: "Test Telugu"},
    {lang: "hi-IN", name: "Test Hindi"},
    {lang: "en-IN", name: "Test English"}
  ];
  speechSynthesis.getVoices = () => window.testSpeechVoices;
  speechSynthesis.speak = (utterance) => window.testUtterances.push({
    text: utterance.text, lang: utterance.lang
  });
  window.SpeechSynthesisUtterance = class {
    constructor(text) { this.text = text; }
  };
})()"""


def check(response, status=200):
    assert response.status == status, response.text()
    return response.json()


def run(context):
    page = context.new_page()
    page.add_init_script(TTS_FIXTURE)
    page_errors = []
    page.on("pageerror", lambda problem: page_errors.append(str(problem)))
    page.goto(base)
    page.get_by_role("button", name="Try Demo").click()
    expect(page.get_by_text("Total Sales", exact=True)).to_be_visible()
    assert check(context.request.get(base + "/api/health")) == {"status": "ok"}

    def call(path, method="get", body=None, status=200, headers=None):
        endpoint = base + "/api/v1" + path
        response = (context.request.post(endpoint, data=body, headers=headers) if method == "post"
                    else context.request.get(endpoint))
        return check(response, status)

    dialog = page.get_by_role("dialog", name="LedgR Floating Voice Copilot")
    editable = dialog.locator("textarea[data-voice-transcript]")
    confirm_button = dialog.get_by_role("button", name="Confirm & Save")
    send_button = dialog.get_by_role("button", name="Send transcript")

    def open_voice():
        if not dialog.is_visible():
            page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
        expect(editable).to_be_enabled()
        dialog.get_by_role("button", name="Focus & Dictate").click()
        expect(editable).to_be_focused()

    def submit(text, pattern=DRAFT, status=201, *, insert=False):
        if insert:
            expect(editable).to_be_focused()
            page.keyboard.insert_text(text)
            expect(editable).to_have_value(text)
        else:
            editable.fill(text)
        with page.expect_response(lambda response: pattern.search(response.url) and response.request.method == "POST") as reply:
            send_button.click()
        return check(reply.value, status)

    def metric(label, amount):
        card = page.get_by_text(label, exact=True).locator("..")
        # Dashboard metrics live alongside their icon and amount inside the same card.
        expect(card.locator("..")).to_contain_text(amount)

    open_voice()
    assert "Wispr Flow" in dialog.inner_text()
    sample = "రమేష్ అన్న, bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్."
    page.route(DRAFT, lambda route: route.abort("internetdisconnected"))
    page.keyboard.insert_text(sample)
    send_button.click()
    expect(dialog.get_by_text("Connection error while contacting LedgR server.")).to_be_visible()
    if args.baseline:
        assert editable.input_value() == "", "Expected the baseline to lose the submitted transcript."
        print("Baseline reproduced: a failed transcript submission erased the input.")
        return
    expect(editable).to_have_value(sample)
    page.unroute(DRAFT)
    expect(editable).to_be_editable()
    editable.fill("")
    editable.focus()
    draft = submit(sample, insert=True)
    assert [draft[key] for key in ("total_paise", "cash_paise", "upi_paise", "credit_paise")] == [50000, 20000, 20000, 10000]
    assert call("/transactions")["items"] == []
    expect(dialog.get_by_text("Rev #1", exact=True)).to_be_visible()
    assert page.evaluate("window.testUtterances.at(-1).lang") == "te-IN"
    assert "100" in page.evaluate("window.testUtterances.at(-1).text")

    turns = re.compile(r"/turns$")
    result = submit("Cash ₹250", turns, 200)
    assert (result["revision"], result["credit_paise"]) == (2, 5000)
    result = submit("Cash ₹250 కాదు, ₹200.", turns, 200)
    assert (result["revision"], result["credit_paise"]) == (3, 10000)
    confirm_path = f"/drafts/{draft['id']}/confirm"
    stale = call(confirm_path, "post", {"revision": 1, "approval": {"source": "button"}}, 409,
                 {"Idempotency-Key": "stale-fixture"})
    assert stale["error"]["code"] == "stale_draft"
    assert call("/transactions")["items"] == []

    approval_attempts = []
    def lose_confirmation(route):
        response = route.fetch()
        approval_attempts.append((route.request.headers["idempotency-key"], route.request.post_data_json))
        assert response.status == 201
        route.abort("internetdisconnected")

    page.route(CONFIRM, lose_confirmation)
    editable.fill("సరే, save చెయ్యి.")
    send_button.click()
    expect(dialog.get_by_role("button", name="Retry Confirmation")).to_be_visible()
    expect(dialog.get_by_text("Transaction Saved", exact=True)).not_to_be_visible()
    expect(confirm_button).to_be_disabled()
    expect(editable).to_be_disabled()
    assert len(call("/transactions")["items"]) == 1
    page.unroute(CONFIRM)
    page.reload()
    page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
    replay = dialog.get_by_role("button", name="Replay Confirmation")
    with page.expect_response(lambda response: CONFIRM.search(response.url)) as reply:
        replay.click()
    saved = check(reply.value)
    try:
        expect(dialog.get_by_text("Transaction Saved", exact=True)).to_be_visible(timeout=2100)
    except AssertionError:
        print(repr(dialog.inner_text(timeout=500)) if dialog.is_visible() else "Voice dialog closed.",
              page_errors, flush=True)
        raise
    assert (reply.value.request.headers["idempotency-key"], reply.value.request.post_data_json) == approval_attempts[0]
    assert saved["payments"][1]["verification_status"] == "pending_verification"
    assert len(call("/transactions")["items"]) == 1
    metric("Total Sales", "₹500")
    metric("Outstanding Credit", "₹100")
    expect(page.get_by_text("₹200 pending verification", exact=True)).to_be_visible()

    ramesh = call("/customers?q=Ramesh")["items"][0]
    assert ramesh["outstanding_paise"] == 10000
    page.goto(base + f"/customers/{ramesh['id']}")
    metric("Outstanding Balance", "₹100")
    open_voice()
    repayment = submit("रमेश ने पुराना उधार ₹५० चुकाया")
    assert repayment["status"] == "clarification_required"
    assert repayment["speech"]["locale"] == "hi-IN"
    expect(confirm_button).to_be_disabled()
    with page.expect_response(lambda response: turns.search(response.url)) as payment_reply:
        dialog.get_by_role("button", name="Cash", exact=True).click()
    assert check(payment_reply.value)["cash_paise"] == 5000
    with page.expect_response(lambda response: CONFIRM.search(response.url)) as repayment_reply:
        confirm_button.click()
    assert check(repayment_reply.value, 201)["kind"] == "repayment"
    metric("Outstanding Balance", "₹50")
    page.goto(base)
    metric("Cash Collected", "₹250")
    metric("Outstanding Credit", "₹50")
    assert call("/dashboard")["sales_paise"] == 50000

    open_voice()
    page.evaluate("window.testSpeechVoices = []")
    before = page.evaluate("window.testUtterances.length")
    query = submit("Today sales ఎంత?", status=200)
    assert query["data"]["sales_paise"] == 50000
    expect(dialog.get_by_text("No te-IN speech voice available", exact=False)).to_be_visible()
    assert page.evaluate("window.testUtterances.length") == before
    upi = submit("UPI payments", status=200)
    assert upi["data"]["upi_collected_paise"] == 20000
    expect(dialog.get_by_text("UPI payments recorded are 200 rupees.", exact=True).first).to_be_visible()
    assert submit("Total expenses", status=200)["data"]["expenses_paise"] == 0

    credit = submit("రమేష్ ఎంత ఇవ్వాలి?", status=200)
    assert credit["data"]["customer"]["outstanding_paise"] == 5000
    page.evaluate("window.testSpeechVoices = [{lang:'te-IN', name:'Test Telugu'}]")
    dialog.get_by_role("button", name="Replay voice answer").click()
    assert page.evaluate("window.testUtterances.at(-1).text") == credit["speech"]["text"]
    dialog.get_by_role("button", name="Mute voice responses").click()
    before = page.evaluate("window.testUtterances.length")
    dialog.get_by_role("button", name="Replay voice answer").click()
    assert page.evaluate("window.testUtterances.length") == before

    call("/products", "post", {"display_name": "Coffee Beans", "unit": "g",
                              "unit_price_paise": 130, "aliases": ["coffee"]}, 201)
    call("/products", "post", {"display_name": "Ground Coffee", "unit": "g", "aliases": ["coffee"]}, 201)
    assert len(submit("What is the coffee price?", status=200)["candidate_products"]) == 2
    with page.expect_response(lambda response: DRAFT.search(response.url) and response.request.method == "POST") as selected:
        dialog.get_by_role("button", name="Coffee Beans (g)", exact=True).click()
    assert check(selected.value)["data"]["product"]["unit_price_paise"] == 130

    product = submit("పావు కిలో చక్కెర అమ్మాను, ₹20 నగదు")
    assert product["product"]["quantity"] == 250
    expect(dialog.get_by_text("Sugar • 250 g", exact=True)).to_be_visible()
    context.set_offline(True)
    expect(dialog.get_by_text("Offline / unavailable", exact=True)).to_be_visible()
    expect(confirm_button).to_be_disabled()
    context.set_offline(False)

    # Block only GET of the saved draft so the app and authentication can still reload.
    def fail_restore(route):
        if route.request.method == "GET":
            route.abort("internetdisconnected")
        else:
            route.continue_()
    page.route(DRAFT_GET, fail_restore)
    page.reload()
    page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
    expect(dialog.get_by_role("button", name="Retry Draft Restore")).to_be_visible()
    page.unroute(DRAFT_GET)
    dialog.get_by_role("button", name="Retry Draft Restore").click()
    expect(dialog.get_by_text("Sugar • 250 g", exact=True)).to_be_visible()
    call(f"/drafts/{product['id']}/turns", "post", {"revision": 1, "transcript": "Quantity 500 g"})
    with page.expect_response(lambda response: CONFIRM.search(response.url)) as stale_reply:
        confirm_button.click()
    assert check(stale_reply.value, 409)["error"]["code"] == "stale_draft"
    dialog.get_by_role("button", name="Refresh Latest Draft").click()
    expect(dialog.get_by_text("Sugar • 500 g", exact=True)).to_be_visible()
    cancelled = submit("రద్దు చేయి", turns, 200)
    assert cancelled["id"] == product["id"] and cancelled["status"] == "cancelled"
    english = submit("Sale ₹19.25 cash")
    assert english["cash_paise"] == 1925 and english["speech"]["locale"] == "en-IN"
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    shopping = submit("Two hundred shopping చేశాడు. Hundred cash ఇచ్చాడు. Hundred UPI చేశాడు.")
    assert shopping["intent"] == "sale"
    assert [shopping[key] for key in ("total_paise", "cash_paise", "upi_paise", "credit_paise")] == [20000, 10000, 10000, 0]
    preview_amounts = dialog.get_by_text("Total Amount", exact=True).locator("..").locator("..")
    for label, amount in (("Total Amount", "₹200"), ("Cash", "₹100"), ("UPI", "₹100"), ("Credit", "₹0")):
        expect(preview_amounts.get_by_text(label, exact=True).locator("..").locator("..")).to_contain_text(amount)
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    billed = submit("రమేష్ billed five hundred, and he paid two hundred in cash. The rest is ఉధార్.")
    assert (billed["total_paise"], billed["cash_paise"], billed["credit_paise"]) == (50000, 20000, 30000)
    expect(dialog.get_by_text("Total Amount", exact=True).locator("..")).to_contain_text("₹500")
    expect(dialog.get_by_text("Credit", exact=True).locator("../..")).to_contain_text("₹300")
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    new_customer = submit("ప్రియా billed five hundred, and he paid two hundred in cash. The rest is ఉధార్.")
    assert new_customer["suggested_customer_name"] == "ప్రియా"
    expect(dialog.get_by_label("New customer name")).to_have_value("ప్రియా")
    expect(confirm_button).to_be_disabled()
    with page.expect_response(lambda response: turns.search(response.url)) as attached:
        dialog.get_by_role("button", name="Add customer to draft").click()
    assert check(attached.value)["customer_name"] == "ప్రియా"
    expect(confirm_button).to_be_enabled()
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    walk_in = submit("Walk-in customer billed five hundred and paid five hundred in cash")
    assert walk_in["customer_id"] is None
    expect(dialog.get_by_text("Walk-in customer", exact=True)).to_be_visible()
    expect(dialog.get_by_role("button", name="Add customer to draft")).to_have_count(0)
    expect(confirm_button).to_be_enabled()
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    inferred = submit("दो सौ cash और तीन सौ UPI.")
    assert inferred["total_inferred"] and inferred["total_paise"] == 50000
    expect(dialog.get_by_text("Total calculated from cash and UPI.", exact=False)).to_be_visible()
    assert submit("Cancel draft", turns, 200)["status"] == "cancelled"
    assert len(call("/transactions")["items"]) == 2

    if args.restart:
        import subprocess
        override = 'services:\n  frontend:\n    ports: !override\n      - "127.0.0.1:3031:80"\n'
        subprocess.run(["docker", "compose", "-p", "ledgr-phase4-e2e", "-f", "docker-compose.yml",
                        "-f", "-", "up", "--detach", "--wait", "--force-recreate"],
                       input=override.encode(), check=True)
        page.reload()
        metric("Total Sales", "₹500")
        metric("Outstanding Credit", "₹50")
        assert len(call("/transactions")["items"]) == 2

    if not dialog.is_visible():
        open_voice()
    options = submit("Reverse last transaction", status=200)
    assert options["intent"] == "reversal_options"
    dialog.get_by_role("button", name=re.compile(r"^Repayment ·")).click()
    expect(dialog.get_by_text("Customer credit increases by ₹50.", exact=True)).to_be_visible()
    dialog.get_by_role("button", name="Confirm reversal").click()
    expect(dialog.get_by_text("Transaction reversed.", exact=True)).to_be_visible()
    metric("Outstanding Credit", "₹100")
    page.goto(base + "/reconciliation")
    expect(page.get_by_role("heading", name="Simulated SMS reconciliation")).to_be_visible()
    page.get_by_label("Synthetic SMS").fill("INR 200 credited via UPI Ref TEST-200001")
    page.get_by_role("button", name="Add simulated SMS").click()
    expect(page.get_by_text(re.compile(r"^Simulated match ·"))).to_be_visible()
    assert call("/dashboard")["upi_pending_paise"] == 20000
    page.goto(base + "/inventory")
    page.get_by_role("button", name="Sugar", exact=True).click()
    page.get_by_label("Low-stock threshold (g)").fill("600")
    page.get_by_role("button", name="Enable stock tracking").click()
    expect(page.get_by_role("button", name="Save inventory settings")).to_be_visible()
    open_voice()
    adjustment = submit("Add stock అర కిలో sugar", status=200)
    assert adjustment["data"]["stock_adjustment"]["delta"] == 500
    dialog.get_by_role("button", name="Confirm stock change").click()
    expect(dialog.get_by_text("Stock updated.", exact=True)).to_be_visible()
    low = submit("Which products are low in stock?", status=200)
    assert low["data"]["inventory"][0]["quantity"] == 500
    expect(dialog.get_by_text("Sugar · 500 g remaining", exact=True)).to_be_visible()
    options = submit("Payment reminder", status=200)
    assert options["candidate_customers"][0]["display_name"] == "Ramesh"
    with page.expect_response(lambda response: DRAFT.search(response.url) and response.request.method == "POST") as reminder_reply:
        dialog.get_by_role("button", name="Ramesh", exact=True).click()
    reminder = check(reminder_reply.value)
    assert "₹100" in reminder["data"]["reminder_text"]
    reminder_input = dialog.get_by_label("Reminder preview", exact=True)
    expect(reminder_input).to_be_visible()
    reminder_input.fill("Please pay ₹100 when convenient.")
    approval_link = dialog.get_by_role("link", name="Approve and open WhatsApp")
    expect(approval_link).to_have_attribute("href", re.compile(r"^https://wa\.me/\?text=.+%E2%82%B9100"))
    workspace = call("/auth/session")["business_id"]
    page.evaluate("() => { indexedDB.open = () => { throw new Error('Test storage blocked'); }; }")
    editable.fill("Sale 10 cash")
    page.wait_for_function(
        "id => JSON.parse(localStorage.getItem('ledgr_voice_state_' + id) || '{}').transcriptText === 'Sale 10 cash'",
        arg=workspace,
    )
    page.reload()
    open_voice()
    expect(editable).to_have_value("Sale 10 cash")
    roman = submit("Aaj ki bikri kitni?", status=200)
    assert roman["speech"]["locale"] == "hi-IN"
    language = dialog.get_by_label("Preferred speech language")
    language.select_option("hi-IN")
    expect(dialog.get_by_role("button", name="Focus & Dictate")).to_be_visible()
    language.select_option("te-IN")
    editable.fill("Sale rendu vandalu cash")
    with page.expect_response(lambda response: DRAFT.search(response.url) and response.request.method == "POST") as regional:
        dialog.get_by_role("button", name="Send transcript").click()
    preview = check(regional.value, 201)
    assert preview["total_paise"] == 20000 and preview["speech"]["locale"] == "te-IN"
    expect(dialog.get_by_role("button", name="Confirm & Save")).to_be_enabled()
    dialog.get_by_role("button", name="Cancel", exact=True).click()
    assert not page_errors, page_errors
    print(f"Browser acceptance passed at {page.viewport_size}. Verified two posted receipts and zero duplicate sales.")


def run_exact_financial_regression(context):
    page = context.new_page()
    page.goto(base)
    page.get_by_role("button", name="Try Demo").click()
    expect(page.get_by_text("Total Sales", exact=True)).to_be_visible()
    page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
    dialog = page.get_by_role("dialog", name="LedgR Floating Voice Copilot")
    editor = dialog.locator("textarea[data-voice-transcript]")

    def send(text, path, status):
        editor.fill(text)
        with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith(path)) as reply:
            dialog.get_by_role("button", name="Send transcript").click()
        return check(reply.value, status)

    def export():
        return check(context.request.get(base + "/api/v1/workspace/export"))["data"]

    draft = send("రమేష్ అన్న, bill five hundred, two hundred cash, two hundred UPI, మిగతాది ఉధార్.", "/drafts", 201)
    assert [draft[key] for key in ("total_paise", "cash_paise", "upi_paise", "credit_paise")] == [50000, 20000, 20000, 10000]
    assert not export()["transactions"]
    revised = send("Cash two hundred fifty చెయ్యి.", "/turns", 200)
    assert revised["revision"] == draft["revision"] + 1
    assert [revised[key] for key in ("total_paise", "cash_paise", "upi_paise", "credit_paise")] == [50000, 25000, 20000, 5000]
    saved = send("సరే, save చెయ్యి.", "/confirm", 201)
    assert saved["total_paise"] == 50000
    repayment = send("రమేష్ old balance లో twenty rupees cash ఇచ్చాడు.", "/drafts", 201)
    assert repayment["intent"] == "repayment" and repayment["cash_paise"] == 2000
    with page.expect_response(lambda r: r.url.endswith("/confirm")) as approved:
        dialog.get_by_role("button", name="Confirm & Save").click()
    assert check(approved.value, 201)["kind"] == "repayment"
    answer = send("Today sales ఎంత?", "/drafts", 200)
    assert answer["data"]["sales_paise"] == 50000
    dashboard = check(context.request.get(base + "/api/v1/dashboard"))
    assert [dashboard[key] for key in ("sales_paise", "cash_collected_paise", "upi_collected_paise",
                                      "outstanding_paise", "upi_pending_paise")] == [50000, 27000, 20000, 3000, 20000]
    data = export()
    assert len(data["transactions"]) == len(data["audit_events"]) == 2
    for receipt in data["transactions"]:
        postings = [row for row in data["ledger_entries"] if row["transaction_id"] == receipt["id"]]
        assert sum(row["amount_paise"] for row in postings if row["side"] == "debit") == receipt["total_paise"]
        assert sum(row["amount_paise"] for row in postings if row["side"] == "credit") == receipt["total_paise"]
    print("Exact multilingual flow passed with balanced postings and INR 30 outstanding.")


def run_submission_smoke(context):
    page = context.new_page()
    page.goto(base)
    page.get_by_role("button", name="Load Sample Shop Data").click()
    expect(page.get_by_text("Total Sales", exact=True)).to_be_visible()
    session = check(context.request.get(base + "/api/v1/auth/session"))
    dashboard = check(context.request.get(base + "/api/v1/dashboard"))
    assert dashboard["outstanding_paise"] == 7500

    expect(page.get_by_role("link", name="Recent Transactions")).to_be_visible()
    expect(page.get_by_role("link", name="Low stock")).to_be_visible()
    expect(page.get_by_text("Sugar", exact=True)).to_be_visible()
    customer = check(context.request.get(base + "/api/v1/customers?q=Ramesh"))["items"][0]
    page.goto(base + "/customers/" + customer["id"])
    page.get_by_label("Customer name", exact=True).fill("Ramesh Kumar")
    page.get_by_role("button", name="Save customer name").click()
    expect(page.get_by_role("heading", name="Ramesh Kumar")).to_be_visible()
    page.get_by_label("Customer name", exact=True).fill("Ramesh")
    page.get_by_role("button", name="Save customer name").click()
    expect(page.get_by_role("heading", name="Ramesh", exact=True)).to_be_visible()

    page.goto(base + "/inventory")
    search = page.get_by_role("searchbox", name="Search inventory")
    search.fill("చక్కెర")
    search.press("Enter")
    expect(page.get_by_role("button", name="Sugar", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Rice", exact=True)).to_have_count(0)

    page.goto(base + "/settings")
    page.get_by_label("Business name").fill("Sample Kirana")
    page.get_by_label("Preferred language").select_option("hi")
    page.get_by_role("button", name="Save profile").click()
    expect(page.get_by_role("status")).to_have_text("प्रोफ़ाइल सहेजी गई।")
    with page.expect_download() as download:
        page.get_by_role("button", name="दुकान का डेटा डाउनलोड करें (JSON)").click()
    assert download.value.suggested_filename == "ledgr-workspace.json"
    assert "Sample Kirana" in download.value.path().read_text(encoding="utf8")
    expect(page.locator("html")).to_have_attribute("lang", "hi")
    page.get_by_label("इंटरफ़ेस की भाषा").select_option("en")
    page.get_by_role("button", name="प्रोफ़ाइल सहेजें").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")

    page.goto(base + "/transactions")
    page.get_by_role("button", name=re.compile(r"^Expense")).click()
    receipt = page.get_by_role("dialog", name="Transaction Receipt")
    receipt.get_by_role("button", name="Review reversal").click()
    expect(receipt.get_by_text("Cash increases by ₹120.")).to_be_visible()
    receipt.get_by_role("button", name="Confirm reversal").click()
    expect(receipt.get_by_text(re.compile(r"^Reversed"))).to_be_visible()

    page.goto(base + "/inventory")
    page.get_by_role("button", name="Sugar", exact=True).click()
    expect(page.get_by_label("Selling price (₹ per kg)")).to_have_value("50")
    page.get_by_label("Selling price (₹ per kg)").fill("60")
    with page.expect_response(lambda response: response.url.endswith("/settings") and response.request.method == "PUT") as saved:
        page.get_by_role("button", name="Save inventory settings").click()
    assert check(saved.value)["unit_price_paise"] == 6

    page.goto(base + "/dashboard")
    page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
    dialog = page.get_by_role("dialog", name="LedgR Floating Voice Copilot")
    dialog.locator("textarea[data-voice-transcript]").fill("Repayment ₹25 cash")
    dialog.get_by_role("button", name="Send transcript").click()
    expect(dialog.get_by_label("Search existing customers")).to_be_visible()
    dialog.get_by_label("Search existing customers").fill("Ramesh")
    dialog.get_by_role("button", name="Ramesh", exact=True).click()
    expect(dialog.get_by_role("button", name="Confirm & Save")).to_be_enabled()

    page.goto(base + "/dashboard")
    page.once("dialog", lambda prompt: prompt.dismiss())
    page.get_by_role("button", name="Reset demo workspace").click()
    assert check(context.request.get(base + "/api/v1/auth/session"))["business_id"] == session["business_id"]
    page.once("dialog", lambda prompt: prompt.accept())
    with page.expect_response("**/api/v1/auth/demo/reset") as reset:
        page.get_by_role("button", name="Reset demo workspace").click()
    assert check(reset.value, 201)["business_id"] != session["business_id"]
    assert check(context.request.get(base + "/api/v1/transactions"))["items"] == []
    print(f"Sample data, profile and export, receipt reversal, inventory pricing, repayment picker and demo reset passed at {page.viewport_size}.")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel=args.channel)
    run(browser.new_context(viewport={"width": 1280, "height": 800}))
    if not args.baseline:
        run(browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))
    if not args.baseline:
        run_exact_financial_regression(browser.new_context())
        run_submission_smoke(browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))
    browser.close()
