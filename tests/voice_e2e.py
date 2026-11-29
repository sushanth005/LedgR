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
    editable = dialog.locator("textarea")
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
    sample = "రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్."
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
    editable.fill("Save చెయ్యి.")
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

    assert not page_errors, page_errors
    print(f"Browser acceptance passed at {page.viewport_size}. Verified two posted receipts and zero duplicate sales.")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel=args.channel)
    run(browser.new_context(viewport={"width": 1280, "height": 800}))
    if not args.baseline:
        run(browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))
    browser.close()
