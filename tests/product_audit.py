"""Capture audit evidence from the isolated localhost Compose stack."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def run(browser, base, output, width, height):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  is_mobile=width < 500, has_touch=width < 500)
    page = context.new_page()
    problems = []
    page.on("pageerror", lambda error: problems.append(str(error)))

    def visit(route, name, locator="h1"):
        page.goto(base + route)
        page.locator(locator).first.wait_for()
        page.wait_for_load_state("networkidle")
        capture(name)

    def capture(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), name
        page.screenshot(path=output / f"{width}-{name}.png")
        print(width, name)

    for route, name in [("/", "welcome"), ("/login", "login"), ("/register", "register")]:
        visit(route, name)
    page.goto(base)
    page.get_by_role("button", name="Load Sample Shop Data").click()
    page.get_by_text("Total Sales", exact=True).wait_for()
    customer = context.request.get(base + "/api/v1/customers").json()["items"][0]["id"]
    for route, name in [
        ("/dashboard", "dashboard"), ("/transactions", "transactions"), ("/customers", "customers"),
        (f"/customers/{customer}", "customer-profile"), ("/inventory", "inventory"),
        ("/reconciliation", "reconciliation"), ("/settings", "settings"),
    ]:
        visit(route, name, "main h1")
    page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
    dialog = page.get_by_role("dialog", name="LedgR Floating Voice Copilot")
    dialog.locator("textarea[data-voice-transcript]").fill("Ramesh bill ₹500, ₹200 cash, ₹200 UPI, remaining credit")
    dialog.get_by_role("button", name="Send transcript").click()
    dialog.get_by_role("button", name="Confirm & Save").scroll_into_view_if_needed()
    capture("confirmation")
    dialog.get_by_role("button", name="Cancel", exact=True).click()
    dialog.locator("textarea[data-voice-transcript]").fill("Today sales ఎంత?")
    dialog.get_by_role("button", name="Send transcript").click()
    page.wait_for_load_state("networkidle")
    capture("assistant")
    page.keyboard.press("Escape")
    for locale, label, metric in (("te", "మొత్తం అమ్మకాలు", "అందిన నగదు"), ("hi", "कुल बिक्री", "मिली नकदी")):
        response = context.request.put(base + "/api/v1/workspace/profile",
                                       data={"business_name": "LedgR Demo Shop", "locale": locale})
        assert response.ok, response.text()
        page.goto(base + "/dashboard")
        page.get_by_text(label, exact=True).wait_for()
        page.get_by_text(metric, exact=True).wait_for()
        assert page.locator("html").get_attribute("lang") == locale
        capture(locale + "-dashboard")
        page.reload()
        page.get_by_text(label, exact=True).wait_for()
        page.get_by_role("button", name="Open Voice Copilot (drag to move)").click()
        page.get_by_role("button", name={"te": "ట్రాన్స్‌క్రిప్ట్ పంపండి", "hi": "ट्रांसक्रिप्ट भेजें"}[locale]).wait_for()
        capture(locale + "-voice")
    assert not problems, problems
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="output/audit")
    args = parser.parse_args()
    root = Path(args.output)
    root.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        for width, height in ((1280, 800), (390, 844)):
            run(browser, "http://127.0.0.1:3031", root, width, height)
