from datetime import timedelta

from sqlalchemy import and_, func, select

from .accounting import receipt
from .catalog import PRODUCT_COLUMNS, match_products
from .common import normalized, scoped
from .customer_api import customer_query
from .parser import customer_matches, has, inquiry
from .product_schema import products, transaction_products
from .reports import boundaries, business_today, dashboard
from .schema import customers, transactions
from .voice_text import speak

METRICS = {
    "sales": ("sales_paise", ("sales", "sale", "అమ్మకం", "అమ్మకాలు", "బిక్రీ", "बिक्री")),
    "expenses": ("expenses_paise", ("expense", "expenses", "ఖర్చు", "ఖర్చులు", "खर्च")),
    "cash": ("cash_collected_paise", ("cash", "నగదు", "नकद", "कैश")),
}
TODAY = ("today", "నేడు", "ఈ రోజు", "ఈరోజు", "आज")
YESTERDAY = ("yesterday", "నిన్న", "कल")
THIS_WEEK = ("this week", "ఈ వారం", "इस हफ्ते", "इस सप्ताह")
LAST_WEEK = ("last week", "గత వారం", "पिछले हफ्ते", "पिछले सप्ताह")
OWED = ("credit", "udhaar", "udhar", "outstanding", "owes", "owe", "due", "dues",
        "బాకీ", "ఉధార్", "అరువు", "ఇవ్వాలి", "उधार", "बकाया")
ASK = ("how much", "what", "who", "which", "show", "list", "tell me", "ఎంత", "ఎవరెవరి",
       "ఎవరు", "చూపించు", "कितना", "कितनी", "कितने", "किसका", "दिखाओ")


def classify_query(transcript):
    text = normalized(transcript)
    asking = "?" in transcript or has(text, ASK)
    period = next((label for label, words in (
        ("today", TODAY), ("yesterday", YESTERDAY), ("this_week", THIS_WEEK), ("last_week", LAST_WEEK),
    ) if has(text, words)), None)
    if has(text, ("price", "ధర", "कीमत", "दाम", "भाव")) and asking and not has(
        text, ("reduce", "discount", "bargain", "తగ్గించు", "कम करो"),
    ):
        return "product_price", None
    if has(text, ("history", "transaction history", "లావాదేవీలు", "लेन देन", "इतिहास")) and asking:
        return "customer_history", None
    if has(text, ("low stock", "low in stock", "తక్కువ నిల్వ", "कम स्टॉक")):
        return "stock_unavailable", None
    if has(text, ("top selling", "best selling", "ఎక్కువగా అమ్మిన", "सबसे ज्यादा बिकने")) and has(
        text, ("product", "products", "items", "వస్తువులు", "उत्पाद"),
    ):
        return "top_products", period or "today"
    repeated = has(text, ("compare", "polchu", "పోల్చు", "तुलना"))
    if repeated and has(text, THIS_WEEK) and has(text, LAST_WEEK):
        return "compare_sales", None
    if (asking or (has(text, ("pending", "outstanding"))
                   and not any(char.isdecimal() for char in text))) and has(text, OWED):
        if has(text, ("highest", "largest", "most", "ఎక్కువ", "सबसे ज्यादा", "सबसे ज़्यादा")):
            return "highest_credit", None
        return "outstanding_credit", None
    for metric, (_, words) in METRICS.items():
        if has(text, words) and (asking or period):
            # A dated transaction statement with an amount still goes through draft review.
            if not asking and any(char.isdecimal() for char in text):
                continue
            return (f"{period}_{metric}" if period else f"today_{metric}"), (metric, period or "today")
    if asking or inquiry(transcript):
        return "question", None
    return None


def date_range(today, period):
    monday = today - timedelta(days=today.weekday())
    if period == "this_week":
        return monday, today
    if period == "last_week":
        return monday - timedelta(days=7), monday - timedelta(days=1)
    if period == "yesterday":
        day = today - timedelta(days=1)
        return day, day
    return today, today


def answer(connection, business, transcript, query, lang, *, customer_id=None, product_id=None):
    intent, scope = query
    result = {"kind": "inquiry", "intent": intent}
    business_id = business["id"]
    today = business_today(business["timezone"])
    phrase, values = "unavailable", {}
    if intent == "top_products":
        start, end = date_range(today, scope)
        lower, upper = boundaries(start, end, business["timezone"])
        revenue = func.sum(transactions.c.total_paise).label("sales_paise")
        rows = connection.execute(select(
            transaction_products.c.product_id.label("id"), transaction_products.c.display_name,
            transaction_products.c.unit, func.sum(transaction_products.c.quantity).label("quantity"), revenue,
        ).join(transactions, and_(transactions.c.business_id == transaction_products.c.business_id,
                                  transactions.c.id == transaction_products.c.transaction_id))
          .where(transaction_products.c.business_id == business_id, transactions.c.occurred_at >= lower,
                 transactions.c.occurred_at < upper)
          .group_by(transaction_products.c.product_id, transaction_products.c.display_name, transaction_products.c.unit)
          .order_by(revenue.desc(), transaction_products.c.product_id).limit(10)).mappings().all()
        result["data"] = {"from": start.isoformat(), "to": end.isoformat(), "products": [dict(row) for row in rows]}
        if rows:
            phrase, values = "top_products", {"name": rows[0]["display_name"], "paise": rows[0]["sales_paise"]}
    elif scope:
        name, period = scope
        stats = dashboard(connection, business, *date_range(today, period))
        result["data"] = stats
        phrase, values = name, {"paise": stats[METRICS[name][0]]}
    elif intent == "compare_sales":
        current = dashboard(connection, business, *date_range(today, "this_week"))
        prior = dashboard(connection, business, *date_range(today, "last_week"))
        result["data"] = {"current": current, "previous": prior}
        phrase, values = "compare", {"paise": current["sales_paise"], "prior_paise": prior["sales_paise"]}
    elif intent in {"outstanding_credit", "highest_credit", "customer_history"}:
        if customer_id:
            selected = scoped(connection, customers, business_id, str(customer_id))
            matches = [{"id": selected["id"], "display_name": selected["display_name"]}]
        else:
            matches = customer_matches(connection, business_id, transcript) if intent != "highest_credit" else []
        if len(matches) > 1 or (not matches and intent == "customer_history"):
            result["candidate_customers"] = matches
            phrase, values = "select", {"entity": "customer"}
        elif matches and intent != "highest_credit":
            record = dict(connection.execute(customer_query(business_id).where(
                customers.c.id == matches[0]["id"],
            )).mappings().one())
            if intent == "customer_history":
                rows = connection.execute(select(transactions).where(
                    transactions.c.business_id == business_id, transactions.c.customer_id == record["id"],
                ).order_by(transactions.c.occurred_at.desc(), transactions.c.id.desc()).limit(10)).mappings().all()
                result["data"] = {"customer": record, "transactions": [receipt(connection, row) for row in rows]}
                phrase, values = "history", {"name": record["display_name"], "count": len(rows)}
            else:
                result["data"] = {"customer": record}
                phrase, values = "customer_credit", {"name": record["display_name"], "paise": record["outstanding_paise"]}
        elif has(normalized(transcript), ("customer", "for", "owes", "owe", "గ్రాహకుడు", "ఇవ్వాలి", "ग्राहक")) and intent == "outstanding_credit":
            result["candidate_customers"] = []
            phrase, values = "select", {"entity": "customer"}
        else:
            base = customer_query(business_id).subquery()
            matches = [dict(row) for row in connection.execute(select(base).where(base.c.outstanding_paise > 0)
                .order_by(base.c.outstanding_paise.desc(), base.c.id).limit(10)).mappings()]
            total = dashboard(connection, business)["outstanding_paise"]
            result["data"] = {"outstanding_paise": total, "customers": matches}
            phrase, values = "credit", {"paise": total}
            if intent == "highest_credit" and matches:
                top = matches[0]
                result["data"]["customer"] = top
                phrase, values = "customer_credit", {"name": top["display_name"], "paise": top["outstanding_paise"]}
    elif intent == "product_price":
        if product_id:
            product = scoped(connection, products, business_id, str(product_id))
            matches = [{column.key: product[column.key] for column in PRODUCT_COLUMNS}]
        else:
            matches = match_products(connection, business_id, transcript)
        if len(matches) == 1:
            product = matches[0]
            result["data"] = {"product": product}
            if product["unit_price_paise"] is not None:
                phrase, values = "price", {
                    "name": product["display_name"], "paise": product["unit_price_paise"],
                    "unit": {"g": "gram", "ml": "millilitre", "count": "item"}[product["unit"]],
                }
        else:
            result["candidate_products"] = matches
            phrase, values = "select", {"entity": "product"}
    elif intent == "stock_unavailable":
        phrase = "stock_unavailable"
    result["speech"] = speak(lang, phrase, **values)
    result["message"] = result["speech"]["text"]
    return result
