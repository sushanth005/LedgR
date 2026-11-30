"""Run paid-amount, concurrency and tenant checks against a disposable PostgreSQL API."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from json import dumps, loads
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def run(base, origin):
    def request(path, *, body=None, cookie=None, key=None, status=200):
        headers = {"Origin": origin}
        if cookie:
            headers["Cookie"] = cookie
        if key:
            headers["Idempotency-Key"] = key
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = dumps(body).encode()
        req = Request(base + "/api/v1" + path, data=data, headers=headers)
        try:
            response = urlopen(req, timeout=15)
        except HTTPError as exc:
            response = exc
        with response:
            result = loads(response.read())
            assert response.status in (status if isinstance(status, tuple) else (status,)), result
            return response.status, response.headers, result

    _, headers, _ = request("/auth/demo", body={}, status=201)
    assert "Secure" in headers["Set-Cookie"] and "HttpOnly" in headers["Set-Cookie"]
    cookie = headers["Set-Cookie"].split(";", 1)[0]

    def draft(text):
        return request("/drafts", body={"transcript": text}, cookie=cookie, status=201)[2]

    def confirm(record, key, statuses):
        return request(
            f"/drafts/{record['id']}/confirm", cookie=cookie, key=key, status=statuses,
            body={"revision": record["revision"], "approval": {"source": "button"}},
        )

    # 25 billion paise exceeds signed PostgreSQL INTEGER, but is valid in LedgR.
    sale = draft("Ramesh bill 25 crore, cash 10 crore, remaining credit")
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: confirm(sale, "pg-concurrency", (200, 201)), range(2)))
    assert sorted(result[0] for result in results) == [200, 201]
    sale_id = results[0][2]["transaction_id"]
    assert results[1][2]["transaction_id"] == sale_id
    assert request("/dashboard", cookie=cookie)[2]["sales_paise"] == 25_000_000_000
    repayment = draft("Ramesh repayment 1 cash")
    confirm(repayment, "pg-repayment", 201)
    rows = request("/workspace/export", cookie=cookie)[2]["data"]
    assert len(rows["transactions"]) == len(rows["audit_events"]) == 2
    for transaction in rows["transactions"]:
        postings = [line for line in rows["ledger_entries"] if line["transaction_id"] == transaction["id"]]
        for side in ("debit", "credit"):
            assert sum(line["amount_paise"] for line in postings if line["side"] == side) == transaction["total_paise"]
    result = request("/drafts", body={"transcript": "Today sales ఎంత?"}, cookie=cookie)
    assert result[2]["data"]["sales_paise"] == 25_000_000_000
    _, foreign_headers, _ = request("/auth/demo", body={}, status=201)
    foreign_cookie = foreign_headers["Set-Cookie"].split(";", 1)[0]
    request(f"/transactions/{sale_id}", cookie=foreign_cookie, status=404)
    _, _, reversed_receipt = request(f"/transactions/{sale_id}/reverse",
                                      body={"approval": "reverse"}, cookie=cookie, key="pg-reversal", status=409)
    assert reversed_receipt["error"]["code"] == "insufficient_receivable"
    _, sample_headers, _ = request("/auth/demo", body={"sample_data": True}, status=201)
    sample_cookie = sample_headers["Set-Cookie"].split(";", 1)[0]
    inventory = request("/inventory?q=Sugar", cookie=sample_cookie)[2]["items"]
    assert len(inventory) == 1 and inventory[0]["quantity"] == 1000
    evidence = request("/reconciliation/sms", cookie=sample_cookie)[2]["items"]
    assert len(evidence) == 1 and len(evidence[0]["candidates"]) == 1
    print("PostgreSQL smoke passed: BIGINT, balanced postings, concurrent replay, isolation, reversal guard, inventory and SMS candidates.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--origin", required=True)
    args = parser.parse_args()
    run(args.url.rstrip("/"), args.origin)
