"""Deterministic transcript interpretation. It never writes records."""
import re
import unicodedata

from sqlalchemy import select

from .accounting import balanced_entries, balance
from .common import Problem, normalized
from .schema import MAX_PAISE, aliases, customers

FIELDS = ("total", "cash", "upi", "credit")
LABELS = {
    "total": ("total bill", "total", "bill", "sale", "sold", "amount", "మొత్తం", "బిల్లు", "कुल", "बिल", "बेचा"),
    "cash": ("cash", "నగదు", "క్యాష్", "कैश", "नकद"),
    "upi": ("upi", "यूपीआई", "యూపీఐ", "యుపిఐ"),
    "credit": ("credit", "udhaar", "udhar", "ఉధార్", "ఉదార్", "అరువు", "ఉధార", "उधार", "बाकी", "बकाया"),
}
REMAINDER = ("rest", "remaining", "remainder", "balance on credit", "మిగతాది", "మిగతా", "बाकी का", "शेष")
REPAYMENT = ("repayment", "repay", "paid back", "old balance", "old dues", "settled",
             "పాత బాకీ", "తిరిగి ఇచ్చాడు", "పాత అప్పు", "चुकाया", "पुराना उधार", "पुराना बकाया")
EXPENSE = ("expense", "rent", "खर्च", "किराया", "ఖర్చు", "అద్దె")
SALE = LABELS["total"] + ("sold to", "record sale", "అమ్మాను", "అమ్మకం", "बिक्री", "बेची")
APPROVALS = frozenset(map(normalized, (
    "confirm", "yes", "yes confirm", "save", "save it", "approve",
    "సరే", "save చెయ్యి", "save చేయి", "సేవ్ చెయ్యి", "సేవ్ చేయి", "అవును",
    "हाँ", "हां", "हाँ सेव करो", "हां सेव करो", "सेव करो", "पुष्टि करो",
)))
MONEY = re.compile(r"(?<![\w.])[-+−]?\s*(?:₹\s*|(?:inr|rs)\.?\s+)?(\d+(?:,\d+)*(?:\.\d+)?)(?!\w|\.\d)", re.I)
NEGATED = re.compile(r"\b(?:not|instead of)\b|కాదు|नहीं")
GROUPING = re.compile(r"(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})")
APPROXIMATE = ("approximately", "about", "around", "maybe", "लगभग", "దాదాపు")


def decimal_text(transcript):
    return "".join(str(unicodedata.decimal(char)) if char.isdecimal() else char
                   for char in unicodedata.normalize("NFKC", transcript).casefold())


def has(text, words):
    return any(f" {word} " in f" {text} " for word in words)


def money_value(match):
    number = match[1]
    whole, _, fraction = number.partition(".")
    if (match[0].strip().startswith(("-", "+", "−")) or not GROUPING.fullmatch(whole)
            or len(fraction) > 2 or len(whole.replace(",", "")) > 11):
        raise ValueError("Unsupported money amount")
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


def allocation(text, intent):
    found = list(MONEY.finditer(text))
    # Reject ranges, alternatives, quantities and partially matched decimal spellings.
    for first, second in zip(found, found[1:]):
        separator = text[first.end():second.start()]
        gap = normalized(separator)
        if gap in {"or", "to", "या", "లేదా"} or (not gap and not re.search(r"[,;]", separator)):
            return {}, "Specify one exact amount for each field."
    if not found:
        return {}, "Specify the amount using digits."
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
        before.append(edge_label(re.split(r"[,;]", left)[-1], leading=True))
        after.append(edge_label(re.split(r"[,;]", right)[0], leading=False))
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
    name = normalized(transcript)
    records = connection.execute(select(customers.c.id, customers.c.display_name, customers.c.normalized_name)
                                 .where(customers.c.business_id == business_id)).all()
    alias_rows = connection.execute(select(aliases.c.customer_id, aliases.c.normalized_name)
                                    .where(aliases.c.business_id == business_id)).all()
    names = {record.id: record.display_name for record in records}
    spans = []
    for customer_id, label in [(row.id, row.normalized_name) for row in records] + list(alias_rows):
        for match in re.finditer(r"(?<!\S)" + re.escape(label) + r"(?!\S)", name):
            spans.append((match.start(), match.end(), customer_id))
    # A full alias suppresses only a shorter overlapping name, never a separate mention.
    selected = {customer_id for start, end, customer_id in spans if not any(
        other_start <= start and end <= other_end and (other_start, other_end) != (start, end)
        for other_start, other_end, _ in spans
    )}
    return [{"id": customer_id, "display_name": names[customer_id]} for customer_id in sorted(selected)]


def inquiry(transcript):
    text = normalized(transcript)
    if has(text, ("how much", "today sales", "sales today", "total sales", "ఎంత", "कितना", "कितनी")):
        if has(text, ("sales", "sale", "అమ్మకం", "అమ్మకాలు", "बिक्री")) and has(
            text, ("today", "నేడు", "ఈ రోజు", "ఈరోజు", "आज")
        ):
            return {"kind": "inquiry", "intent": "today_sales", "message": "Today's recorded sales."}
        return {"kind": "inquiry", "intent": "question", "message": "This question does not post a transaction."}
    if "?" in transcript or has(text, ("price", "discount", "negotiate", "can you reduce", "ఇస్తారా", "दाम", "भाव")):
        return {"kind": "inquiry", "intent": "question", "message": "This question does not post a transaction."}
    return None


def parse_new(connection, business_id, transcript):
    if result := inquiry(transcript):
        return result
    text = decimal_text(transcript)
    words = normalized(text)
    intent = next((intent for intent, vocabulary in
                   (("repayment", REPAYMENT), ("expense", EXPENSE), ("sale", SALE)) if has(words, vocabulary)), None)
    if not intent:
        return {"kind": "inquiry", "intent": "unsupported",
                "message": "Say whether this is a sale, repayment or expense."}
    amounts, issue = allocation(text, intent)
    if NEGATED.search(text) or has(words, ("cancel", "don t", "do not", "मत", "వద్దు")):
        issue = "Restate the transaction without alternatives or negation."
    if has(words, APPROXIMATE):
        issue = "Specify one exact amount for each field."
    if has(words, REPAYMENT) and has(words, EXPENSE + ("sale", "sold", "అమ్మాను", "बिक्री")):
        issue = "Start a separate draft for each transaction."
    matches = customer_matches(connection, business_id, text)
    # An explicitly named customer must be resolved, even for a fully paid sale.
    explicit = re.search(r"(?:^|\s)(?:customer|sold to|గ్రాహకుడు|ग्राहक)\s+([^,;₹]+)", text)
    return {
        "intent": intent, "amounts": amounts, "amount_issue": issue,
        "remainder": intent == "sale" and has(words, LABELS["credit"]) and has(words, REMAINDER),
        "customer_id": matches[0]["id"] if len(matches) == 1 else None,
        "candidates": matches if len(matches) > 1 else [],
        "customer_needed": bool(explicit),
    }


def correction(connection, business_id, payload, transcript):
    words = normalized(transcript)
    text = decimal_text(transcript)
    if words in APPROVALS:
        raise Problem(422, "explicit_confirmation_required", "Use the confirmation endpoint to post the reviewed draft.")
    amounts = dict(payload["amounts"])
    matches = customer_matches(connection, business_id, text)
    values = list(MONEY.finditer(text))
    opposed = has(words, APPROXIMATE + ("cancel", "don t", "do not", "मत", "వద్దు"))
    if matches and not values and not (opposed or NEGATED.search(text)):
        return {**payload, "customer_id": matches[0]["id"] if len(matches) == 1 else None,
                "candidates": matches if len(matches) > 1 else []}
    if has(words, ("customer", "గ్రాహకుడు", "ग्राहक")):
        return {**payload, "customer_id": None, "customer_needed": True, "candidates": []}
    fields = [field for field in FIELDS if has(words, LABELS[field])]
    if (not values and not (opposed or NEGATED.search(text)) and len(fields) == 1
            and fields[0] in ("cash", "upi") and payload["intent"] != "sale"):
        total = amounts.get("total")
        if total is not None and not payload["amount_issue"]:
            return {**payload, "turn_issue": None,
                    "amounts": {**amounts, "cash": 0, "upi": 0, fields[0]: total}}
    if NEGATED.search(text):
        # A comma after negation distinguishes "old, rejected; new" from
        # "new, not old". Ask for one value when the syntax is unclear.
        if len(values) == 2 and re.fullmatch(r"\s*(?:కాదు|नहीं|not)\s*[,;]\s*",
                                            text[values[0].end():values[1].start()]):
            values = values[1:]
        else:
            values = []
    if opposed:
        values = []
    if len(fields) == len(values) == 1:
        try:
            amount = money_value(values[0])
        except ValueError:
            pass
        else:
            field = fields[0]
            if payload["amount_issue"]:
                raise Problem(422, "restate_transaction", "Start a new draft with one exact amount per field.")
            if field == "total" or not amounts:
                amounts[field] = amount
            elif field in {"cash", "upi"} and payload["intent"] != "sale":
                amounts.update(cash=0, upi=0)
                amounts[field] = amount
            else:
                amounts[field] = amount
            return {**payload, "amounts": amounts, "turn_issue": None,
                    "remainder": payload["remainder"] and field != "credit"}
    return {**payload, "turn_issue": "Specify one field and its exact corrected amount."}


def preview(connection, business_id, payload):
    amount = payload["amounts"]
    total, cash, upi, credit = (amount.get(field) for field in FIELDS)
    customer_id, intent = payload["customer_id"], payload["intent"]
    if payload["remainder"] and total is not None:
        credit = total - (cash or 0) - (upi or 0)
    issue = payload.get("turn_issue") or payload["amount_issue"]
    if not issue and payload["candidates"]:
        issue = "More than one customer matches. Select a customer."
    if not issue and not customer_id and (payload["customer_needed"] or credit or intent == "repayment"):
        issue = "Select the customer for this transaction."
    if not issue and total is not None and cash is upi is credit is None:
        issue = "Specify cash, UPI or credit and the amount."
    if not issue:
        try:
            balanced_entries(intent, total, cash or 0, upi or 0, credit or 0, customer_id)
            if intent == "repayment" and total > balance(connection, business_id, customer_id):
                issue = "Repayment exceeds the customer's outstanding balance."
        except Problem as exc:
            issue = exc.message
    return {
        "intent": intent, "customer_id": customer_id, "total_paise": total, "cash_paise": cash or 0,
        "upi_paise": upi or 0, "credit_paise": credit or 0, "clarification": issue,
        "candidate_customers": payload["candidates"],
    }
