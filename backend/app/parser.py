"""Deterministic transcript interpretation. It never writes records."""
import re

from sqlalchemy import select

from .accounting import balanced_entries, balance
from .catalog import extract_quantity, match_names, match_products
from .common import Problem, normalized, scoped
from .number_normalization import GROUPING, RUPEES, NumberText, normalize_numbers
from .schema import MAX_PAISE, aliases, customers

FIELDS = ("total", "cash", "upi", "credit")
SALE_EVENTS = ("sale", "sold", "sold to", "billed", "record sale", "shopping చేశాడు", "shopping చేసింది",
               "shopping chesadu", "shopping chesindi", "bill అయ్యింది", "bill ayindi", "bill ayyindi",
               "అమ్మాను", "అమ్మకం", "సరుకులు తీసుకున్నాడు", "సరుకులు తీసుకుంది",
               "samaan liya", "saman liya", "सामान लिया", "बिक्री", "बेची", "बेचा", "bikri")
TENDER_RECEIVED = ("ఇచ్చాడు", "ఇచ్చింది", "ichadu", "ichchadu", "పంపించాడు", "పంపింది",
                   "chesadu", "చేశాడు", "చేసింది", "दिया", "भेजा", "diya", "bheja")
LABELS = {
    "total": ("total bill", "total", "bill", "amount", "మొత్తం", "బిల్లు", "mottam", "कुल", "बिल") + SALE_EVENTS,
    "cash": ("cash", "in cash", "by cash", "నగదు", "క్యాష్", "nagadu", "कैश", "नकद", "nakad"),
    "upi": ("upi", "via upi", "by upi", "through upi", "यूपीआई", "యూపీఐ", "యుపిఐ", "online పంపించాడు", "online pampinchadu",
            "online payment", "ऑनलाइन भुगतान", "ऑनलाइन भेजा"),
    "credit": ("credit", "udhaar", "udhar", "ఉధార్", "ఉదార్", "అరువు", "ఉధార", "బాకీ", "అప్పు",
               "baaki", "appu", "उधार", "बाकी", "बकाया"),
}
REMAINDER = ("rest", "remaining", "remainder", "balance on credit", "మిగతాది", "మిగతా", "migatadi",
             "migata", "बाकी का", "बाकी उधार", "शेष")
REPAYMENT = ("repayment", "repay", "paid back", "old balance", "old dues", "settled",
             "పాత బాకీ", "తిరిగి ఇచ్చాడు", "పాత అప్పు", "paata baaki", "paata appu", "चुकाया",
             "पुराना उधार", "पुराना बकाया", "purana udhar", "purana baki")
ADVANCE = ("advance", "prepayment", "prepaid", "ముందస్తు చెల్లింపు", "అడ్వాన్స్", "अग्रिम", "एडवांस")
EXPENSE = ("expense", "rent", "खर्च", "किराया", "ఖర్చు", "అద్దె", "electricity bill", "electric bill", "power bill", "current bill", "water bill",
           "internet bill", "utility bill", "transport expense", "supplier payment", "salary paid", "paid wages", "కరెంటు బిల్లు",
           "విద్యుత్ బిల్లు", "నీటి బిల్లు", "बिजली बिल", "बिजली का बिल", "पानी का बिल")
PRODUCT_TERMS = ("product", "item", "ఉత్పత్తి", "వస్తువు", "उत्पाद", "सामान")
CANCELLATIONS = frozenset(map(normalized, (
    "cancel", "cancel draft", "discard draft", "cancel transaction",
    "రద్దు", "రద్దు చేయి", "క్యాన్సల్ చెయ్యి", "रद्द करो", "ड्राफ्ट रद्द करो", "कैंसल करो",
)))
APPROVALS = frozenset(map(normalized, (
    "confirm", "yes", "yes confirm", "save", "save it", "approve",
    "సరే", "సరే save చెయ్యి", "సరే save చేయి", "sare save cheyyi", "save చెయ్యి", "save చేయి", "సేవ్ చెయ్యి", "సేవ్ చేయి", "అవును",
    "हाँ", "हां", "हाँ सेव करो", "हां सेव करो", "सेव करो", "पुष्टि करो",
)))
MONEY = re.compile(
    rf"(?<![\w.])[-+−]?\s*(?:₹\s*|(?:{RUPEES})\s*)?(\d+(?:,\d+)*(?:\.\d+)?)(?!\w|\.\d)"
    rf"(?:\s*(?:{RUPEES})(?!\w))?"
)
CLAUSE = re.compile(r"[,;!?।\n]|(?<!\d)\.|\.(?!\d)")
NEGATED = re.compile(r"\b(?:not|instead of|kaadu|nahi)\b|కాదు|नहीं")
APPROXIMATE = ("approximately", "about", "around", "maybe", "at least", "at most", "between", "लगभग", "దాదాపు")
FOREIGN_CURRENCY = re.compile(r"[$€£¥]|\b(?:usd|eur|gbp|dollars?|euros?|pounds?|yen)\b")
MISSING_CREDIT = "Specify an exact credit amount or say remaining credit."
MISSING_AMOUNT = "Specify the amount in rupees."
NAME_BEFORE_BILL = re.compile(
    r"^\s*(?:(?:new customer|customer|గ్రాహకుడు|ग्राहक)\s+)?([^,;.!?₹]+?)(?:\s*,\s*|\s+)(?:billed|bill|బిల్లు|बिल)(?=\s|[,₹:]|$)",
    re.I,
)


def proposed_name(text):
    name = text.strip(" \t\r\n,.:;!?।")
    words = normalized(name)
    if (not 1 <= len(words.split()) <= 5 or len(name) > 100 or any(char.isdecimal() for char in name)
            or words in {"a", "an", "was", "were", "has", "had"}
            or has(words, ("i", "he", "she", "they", "we", "it", "the", "total", "sale", "record", "new",
                           "for", "rupees", "cash", "upi", "customer", "గ్రాహకుడు", "ग्राहक",
                           "walk in", "walkin", "unknown", "anonymous", "unnamed", "guest",
                           "bill", "billed", "paid", "pays", "gave"))):
        return None
    prepared = normalize_numbers(name)
    return None if prepared.ambiguous or any(char.isdecimal() for char in prepared.text) else name


def has(text, words):
    return any(f" {word} " in f" {text} " for word in words)


def money_value(match):
    number = match[1]
    whole, _, fraction = number.partition(".")
    if (match[0].strip().startswith(("-", "+", "−")) or not GROUPING.fullmatch(whole)
            or len(fraction) > 2 or len(whole.replace(",", "")) > 11):
        raise ValueError("Unsupported money amount")
    if len(whole) >= 10 and match[0].strip() == number and "," not in whole:
        raise ValueError("An unmarked number may be an identifier")
    value = int(whole.replace(",", "")) * 100 + int(fraction.ljust(2, "0"))
    if value > MAX_PAISE:
        raise ValueError("Amount exceeds the supported range")
    return value


def edge_label(text, *, leading):
    words = normalized(text)
    matches = []
    for field, aliases_for_field in LABELS.items():
        for alias in aliases_for_field:
            matches_label = (f" {words}".endswith(f" {alias}") if leading
                             else f"{words} ".startswith(f"{alias} "))
            if matches_label:
                matches.append((len(alias), field))
    return max(matches, default=(0, None))[1]


def allocation(text, intent, ambiguous=False):
    if FOREIGN_CURRENCY.search(text):
        return {}, "Use an INR amount."
    if ambiguous:
        return {}, "Specify one unambiguous numeric amount for each payment field."
    found = list(MONEY.finditer(text))
    if re.search(r"\d", MONEY.sub(" ", text)):
        return {}, "Use one unambiguous numeric amount for each payment field."
    # Reject ranges, alternatives, quantities and partially matched decimal spellings.
    for first, second in zip(found, found[1:]):
        separator = text[first.end():second.start()]
        gap = normalized(separator)
        if gap in {"or", "to", "ya", "या", "లేదా", "leda"} or (not gap and not CLAUSE.search(separator)):
            return {}, "Specify one exact amount for each field."
    if not found:
        return {}, MISSING_AMOUNT
    try:
        values = [money_value(match) for match in found]
    except ValueError:
        return {}, "Use nonnegative INR amounts with at most two decimal places."

    if len(found) == 1:
        methods = [field for field in FIELDS[1:] if has(normalized(text), LABELS[field])]
        if intent != "sale":
            methods = [field for field in methods if field != "credit"]
        if len(methods) == 1:
            return {"total": values[0], methods[0]: values[0]}, None
        if len(methods) > 1:
            return {"total": values[0]}, "Specify how much goes to each payment method."
        return {"total": values[0]}, None

    before, after = [], []
    for index, match in enumerate(found):
        left = text[found[index - 1].end() if index else 0:match.start()]
        right = text[match.end():found[index + 1].start() if index + 1 < len(found) else len(text)]
        # A separating comma or semicolon belongs to the clause boundary.
        before.append(edge_label(CLAUSE.split(left)[-1], leading=True))
        after.append(edge_label(CLAUSE.split(right)[0], leading=False))
    # Keep a leading total such as "bill 500" fixed when later allocations trail amounts.
    if before[0] == "total":
        after[0] = "total"
    options = [candidate for candidate in (before, after) if None not in candidate
               and len(set(candidate)) == len(candidate)]
    if not options:
        # Comma-delimited clauses may mix leading and trailing labels.
        mixed = [left or right if not left or not right or left == right else None
                 for left, right in zip(before, after)]
        if None not in mixed and len(set(mixed)) == len(mixed):
            options = [mixed]
    if not options or any(option != options[0] for option in options):
        return {}, "Label each amount with its total, cash, UPI or credit field."
    return dict(zip(options[0], values)), None


def customer_matches(connection, business_id, transcript):
    records = connection.execute(select(customers.c.id, customers.c.display_name, customers.c.normalized_name)
                                 .where(customers.c.business_id == business_id)).all()
    alias_rows = connection.execute(select(aliases.c.customer_id, aliases.c.normalized_name)
                                    .where(aliases.c.business_id == business_id)).all()
    names = {record.id: record.display_name for record in records}
    selected = match_names(transcript, [(row.id, row.normalized_name) for row in records] + list(alias_rows))
    return [{"id": customer_id, "display_name": names[customer_id]} for customer_id in sorted(selected)]


def inquiry(transcript):
    text = normalized(transcript)
    if has(text, ("how much", "today sales", "sales today", "total sales", "ఎంత", "कितना", "कितनी")):
        if has(text, ("sales", "sale", "అమ్మకం", "అమ్మకాలు", "बिक्री")) and has(
            text, ("today", "నేడు", "ఈ రోజు", "ఈరోజు", "आज")
        ):
            return {"kind": "inquiry", "intent": "today_sales", "message": "Today's recorded sales."}
        return {"kind": "inquiry", "intent": "question", "message": "This question does not post a transaction."}
    if "?" in transcript or has(text, (
        "price", "discount", "negotiate", "can i pay", "could i pay", "would pay", "will pay",
        "can you reduce", "can we pay", "ఇస్తారా", "ఇవ్వొచ్చా", "ఇస్తాను", "दाम", "भाव", "दे सकते",
    )):
        return {"kind": "inquiry", "intent": "question", "message": "This question does not post a transaction."}
    return None


def parse_new(connection, business_id, transcript: NumberText):
    text = transcript.text
    words = normalized(text)
    if has(words, ADVANCE):
        return {"kind": "inquiry", "intent": "advance_unavailable",
                "message": "Customer advances are unavailable in this prototype."}
    matches = customer_matches(connection, business_id, transcript.original)
    tenders = [field for field in ("cash", "upi") if has(words, LABELS[field])]
    intent = next((intent for intent, vocabulary in
                   (("repayment", REPAYMENT), ("expense", EXPENSE), ("sale", LABELS["total"]))
                   if has(words, vocabulary)), None)
    if (not intent and MONEY.search(text)
            and (len(tenders) == 2 or (tenders and matches and has(words, TENDER_RECEIVED)))):
        intent = "sale"
    if not intent:
        message = ("Was this payment for a new sale or for an old balance?"
                   if has(words, ("payment received", "received payment"))
                   else "Say whether this is a sale, repayment or expense.")
        return {"kind": "inquiry", "intent": "unsupported",
                "message": message}
    quantity, money_text, quantity_issue = extract_quantity(text) if intent == "sale" else (None, text, False)
    amounts, issue = allocation(money_text, intent, transcript.ambiguous)
    if NEGATED.search(text) or has(words, ("cancel", "don t", "do not", "मत", "వద్దు")):
        issue = "Restate the transaction without alternatives or negation."
    if has(words, APPROXIMATE):
        issue = "Specify one exact amount for each field."
    strong_intents = (REPAYMENT, EXPENSE, SALE_EVENTS)
    if sum(has(words, vocabulary) for vocabulary in strong_intents) > 1:
        issue = "Start a separate draft for each transaction."
    remainder = intent == "sale" and has(words, LABELS["credit"]) and has(words, REMAINDER)
    if remainder and "credit" in amounts:
        issue = "Choose either an exact credit amount or the remaining balance."
    elif not issue and intent == "sale" and has(words, LABELS["credit"]) and not remainder and "credit" not in amounts:
        issue = MISSING_CREDIT
    total_inferred = not issue and intent == "sale" and set(amounts) == {"cash", "upi"} and not has(words, LABELS["credit"])
    if total_inferred:
        amounts["total"] = amounts["cash"] + amounts["upi"]
    elif not issue and amounts and "total" not in amounts:
        issue = MISSING_AMOUNT
    product_matches = match_products(connection, business_id, transcript.original) if intent == "sale" else []
    product = product_matches[0] if len(product_matches) == 1 else None
    suggested_methods = [field for field in FIELDS[1:] if has(words, LABELS[field])
                         and (intent == "sale" or field != "credit")]
    # An explicitly named customer must be resolved, even for a fully paid sale.
    explicit = re.search(r"(?:^|\s)(?:customer|sold to|గ్రాహకుడు|ग्राहक)\s+([^,;₹]+)", text)
    prefix = NAME_BEFORE_BILL.search(transcript.original)
    suggestion = proposed_name(prefix[1]) if intent == "sale" and not matches and prefix else None
    if explicit:
        # Generic customer language alone is not a name. Inspect only the words before an amount.
        explicit_name = proposed_name(MONEY.split(explicit[1], maxsplit=1)[0])
    else:
        explicit_name = None
    return {
        "intent": intent, "amounts": amounts, "amount_issue": issue,
        "total_inferred": bool(total_inferred),
        "remainder": remainder and "credit" not in amounts,
        "customer_id": matches[0]["id"] if len(matches) == 1 else None,
        "candidates": matches if len(matches) > 1 else [],
        "customer_needed": bool(explicit_name or suggestion),
        "suggested_customer_name": suggestion,
        "product": product,
        "product_candidates": product_matches if len(product_matches) > 1 else [],
        "product_needed": bool(product_matches or quantity or quantity_issue or has(words, PRODUCT_TERMS))
        and intent == "sale",
        "quantity": quantity,
        "quantity_issue": quantity_issue,
        "method_hint": suggested_methods[0] if len(suggested_methods) == 1 else None,
        "single_tender": len(list(MONEY.finditer(money_text))) == 1 and len(amounts) == 2,
    }


def correction(connection, business_id, payload, transcript: NumberText):
    text = transcript.text
    words = normalized(text)
    if words in APPROVALS:
        raise Problem(422, "explicit_confirmation_required", "Use the confirmation endpoint to post the reviewed draft.")
    amounts = dict(payload["amounts"])
    matches = customer_matches(connection, business_id, transcript.original)
    values = list(MONEY.finditer(text))
    opposed = transcript.ambiguous or has(words, APPROXIMATE + ADVANCE + ("cancel", "don t", "do not", "मत", "వద్దు"))
    if payload["intent"] == "sale" and not (opposed or NEGATED.search(text)):
        quantity, rest, quantity_issue = extract_quantity(text)
        if (quantity or quantity_issue) and not MONEY.search(rest):
            products = match_products(connection, business_id, transcript.original)
            revised = select_product(payload, products) if products or has(words, PRODUCT_TERMS) else payload
            return {**revised, "quantity": quantity, "quantity_issue": quantity_issue, "product_needed": True}
        if not values and (payload.get("product_needed") or has(words, PRODUCT_TERMS)):
            products = match_products(connection, business_id, transcript.original)
            if products or has(words, PRODUCT_TERMS):
                return select_product(payload, products)
    if matches and not values and not (opposed or NEGATED.search(text)):
        return {**payload, "customer_id": matches[0]["id"] if len(matches) == 1 else None,
                "candidates": matches if len(matches) > 1 else []}
    customer_prefix = re.match(r"^\s*(?:new customer|customer|గ్రాహకుడు|ग्राहक)\s+(.+)", transcript.original, re.I)
    if (not matches and payload["intent"] == "sale" and not values and not opposed and not NEGATED.search(text)
            and (customer_prefix or (not payload["customer_id"] and payload["customer_needed"]))):
        suggestion = proposed_name(customer_prefix[1] if customer_prefix else transcript.original)
        if suggestion:
            return {**payload, "customer_id": None, "customer_needed": True, "candidates": [],
                    "suggested_customer_name": suggestion}
    if has(words, ("customer", "గ్రాహకుడు", "ग्राहक")):
        return {**payload, "customer_id": None, "customer_needed": True, "candidates": []}
    fields = [field for field in FIELDS if has(words, LABELS[field])]
    if (not values and not (opposed or NEGATED.search(text)) and len(fields) == 1
            and fields[0] in ("cash", "upi", "credit")
            and (payload["intent"] == "sale" or fields[0] != "credit")):
        total = amounts.get("total")
        if (total is not None and not payload["amount_issue"] and
                not any(amounts.get(field) for field in FIELDS[1:]) and not payload["remainder"]):
            return {**payload, "turn_issue": None, "single_tender": True, "amounts": {"total": total, fields[0]: total}}
    if (payload["amount_issue"] == MISSING_CREDIT and not values and not opposed
            and not NEGATED.search(text) and fields == ["credit"] and has(words, REMAINDER)):
        return {**payload, "amount_issue": None, "turn_issue": None, "remainder": True}
    if NEGATED.search(text):
        # A comma after negation distinguishes "old, rejected; new" from
        # "new, not old". Ask for one value when the syntax is unclear.
        if len(values) == 2 and re.fullmatch(r"\s*(?:(?:కాదు|kaadu|नहीं|nahi)\s*[,;.।]?|not\s*[,;.])\s*",
                                            text[values[0].end():values[1].start()]):
            values = values[1:]
        else:
            values = []
    if opposed:
        values = []
    if FOREIGN_CURRENCY.search(text) or re.search(r"\d", MONEY.sub(" ", text)):
        values = []
    missing_total = "total" not in amounts and payload["amount_issue"] in {MISSING_AMOUNT, "Specify the amount using digits."}
    if missing_total and len(values) == 1 and (not fields or fields == ["total"]):
        fields = ["total"]
    if len(fields) == len(values) == 1:
        try:
            amount = money_value(values[0])
        except ValueError:
            pass
        else:
            field = fields[0]
            if (payload["amount_issue"] and not missing_total
                    and not (payload["amount_issue"] == MISSING_CREDIT and field == "credit")):
                raise Problem(422, "restate_transaction", "Restate the complete transaction.")
            if field == "total" or not amounts:
                if missing_total and payload.get("method_hint") and not payload["remainder"]:
                    amounts[payload["method_hint"]] = amount
                elif payload.get("single_tender") and field == "total":
                    for method in FIELDS[1:]:
                        if amounts.get(method) == amounts.get("total"):
                            amounts[method] = amount
                            break
                amounts[field] = amount
            elif (field in {"cash", "upi"}
                  and payload.get("single_tender") and not amounts.get(field)
                  and (payload["intent"] != "sale" or amount == amounts.get("total"))):
                amounts.update(cash=0, upi=0)
                amounts[field] = amount
            else:
                amounts[field] = amount
            inferred = payload.get("total_inferred") and field in {"cash", "upi"}
            if inferred:
                amounts["total"] = amounts["cash"] + amounts["upi"]
            return {**payload, "amounts": amounts, "turn_issue": None,
                    "amount_issue": MISSING_AMOUNT if "total" not in amounts else None,
                    "total_inferred": bool(inferred),
                    "single_tender": (len([method for method in FIELDS[1:] if amounts.get(method)]) == 1
                                      and amounts.get(field) == amounts.get("total")
                                      and (field == "total" or field in {"cash", "upi"})),
                    "remainder": payload["remainder"] and field != "credit"}
    return {**payload, "turn_issue": "Specify one field and its exact corrected amount."}


def select_product(payload, matches):
    return {**payload, "product_needed": True, "product": matches[0] if len(matches) == 1 else None,
            "product_candidates": matches if len(matches) > 1 else []}


def preview(connection, business_id, payload):
    amount = payload["amounts"]
    total, cash, upi, credit = (amount.get(field) for field in FIELDS)
    customer_id, intent = payload["customer_id"], payload["intent"]
    if payload["remainder"] and total is not None:
        credit = total - (cash or 0) - (upi or 0)
    issue = payload.get("turn_issue") or payload["amount_issue"]
    code = ("amount_required" if issue in {MISSING_AMOUNT, "Specify the amount using digits."}
            else "amount_clarification") if issue else None
    product = payload.get("product")
    quantity = payload.get("quantity")
    if not issue and payload.get("product_needed"):
        if not product:
            issue = "Select the product for this sale."
            code = "product_required"
        elif payload.get("quantity_issue") or (quantity and quantity["unit"] != product["unit"]):
            issue = f"Specify one product quantity using {product['unit']}."
            code = "product_quantity"
    if not issue and payload["candidates"]:
        issue = "More than one customer matches. Select a customer."
        code = "customer_required"
    if not issue and not customer_id and (payload["customer_needed"] or credit or intent == "repayment"):
        issue = "Select the customer for this transaction."
        code = "customer_required"
    if not issue and total is not None and cash is upi is credit is None:
        issue = "Specify cash, UPI or credit and the amount."
        code = "payment_required"
    if not issue:
        try:
            balanced_entries(intent, total, cash or 0, upi or 0, credit or 0, customer_id)
            if intent == "repayment" and total > balance(connection, business_id, customer_id):
                issue = "Repayment exceeds the customer's outstanding balance."
                code = "insufficient_receivable"
        except Problem as exc:
            issue = exc.message
            code = exc.code
    result = {
        "intent": intent, "customer_id": customer_id, "total_paise": total, "cash_paise": cash or 0,
        "upi_paise": upi or 0, "credit_paise": credit or 0, "clarification": issue,
        "candidate_customers": payload["candidates"],
        "clarification_code": code,
    }
    if customer_id:
        result["customer_name"] = scoped(connection, customers, business_id, customer_id)["display_name"]
    elif payload.get("suggested_customer_name"):
        result["suggested_customer_name"] = payload["suggested_customer_name"]
    if payload.get("total_inferred"):
        result["total_inferred"] = True
    if payload.get("product_needed"):
        result["candidate_products"] = payload.get("product_candidates", [])
        result["product"] = {**product, "quantity": quantity["quantity"] if quantity else None} if product else None
        if quantity:
            result["product_quantity"] = quantity
    return result
