from dataclasses import dataclass

from sqlalchemy import BigInteger, cast, case, func, insert, select

from .common import Problem, now, scoped, timestamp, uid
from .inventory import capture_sale
from .product_schema import products, transaction_products
from .reversal_schema import reversals
from .schema import MAX_PAISE, audit, customers, ledger, payments, transactions

RECEIVABLE = "CUSTOMER_RECEIVABLE"


@dataclass(frozen=True)
class Posting:
    account: str
    side: str
    amount: int
    customer_id: str | None = None


def balanced_entries(intent, total, cash, upi, credit, customer_id):
    values = (total, cash, upi, credit)
    if any(type(value) is not int or not 0 <= value <= MAX_PAISE for value in values) or total == 0:
        raise Problem(422, "invalid_amount", "Amounts must be whole paise and within the supported range.")
    if total != cash + upi + credit:
        raise Problem(422, "invalid_split", "Cash, UPI and credit must add up to the total.")
    if intent not in {"sale", "repayment", "expense"} or (intent != "sale" and credit):
        raise Problem(422, "invalid_transaction", "Credit allocation is only available for sales.")
    if (credit or intent == "repayment") and not customer_id:
        raise Problem(422, "customer_required", "Select a customer for credit or repayment.")

    side = "credit" if intent == "expense" else "debit"
    lines = [Posting(account, side, value)
             for account, value in (("CASH", cash), ("UPI_RECORDED", upi)) if value]
    if credit:
        lines.append(Posting(RECEIVABLE, "debit", credit, customer_id))
    if intent == "sale":
        lines.append(Posting("SALES_REVENUE", "credit", total))
    elif intent == "expense":
        lines.append(Posting("EXPENSE", "debit", total))
    else:
        lines.append(Posting(RECEIVABLE, "credit", total, customer_id))
    return lines


def signed_receivable():
    return case((ledger.c.side == "debit", ledger.c.amount_paise), else_=-ledger.c.amount_paise)


def balance(connection, business_id, customer_id):
    return connection.scalar(select(func.coalesce(cast(func.sum(signed_receivable()), BigInteger), 0)).where(
        ledger.c.business_id == business_id, ledger.c.customer_id == customer_id,
        ledger.c.account == RECEIVABLE,
    ))


def post_confirmed(connection, business_id, actor_id, draft_id, payload, *, audit_event="draft_confirmed"):
    """Append a journal using the caller's approval transaction and write lock."""
    intent, customer_id = payload["intent"], payload.get("customer_id")
    total, cash, upi, credit = (payload[f"{field}_paise"] for field in ("total", "cash", "upi", "credit"))
    lines = balanced_entries(intent, total, cash, upi, credit, customer_id)
    if customer_id:
        scoped(connection, customers, business_id, customer_id)
    product = payload.get("product")
    if product:
        current = scoped(connection, products, business_id, product["id"])
        if intent != "sale" or product["unit"] != current["unit"]:
            raise Problem(422, "invalid_product", "Review the product and its quantity.")
    if intent == "repayment" and total > balance(connection, business_id, customer_id):
        raise Problem(409, "insufficient_receivable", "Repayment exceeds the customer's outstanding balance.")

    transaction_id, created = uid(), now()
    record = dict(id=transaction_id, business_id=business_id, source_draft_id=draft_id, customer_id=customer_id,
                  kind=intent, total_paise=total, credit_paise=credit, currency="INR",
                  occurred_at=created, created_at=created)
    connection.execute(insert(transactions).values(**record))
    if product:
        connection.execute(insert(transaction_products).values(
            transaction_id=transaction_id, business_id=business_id, product_id=product["id"],
            display_name=product["display_name"], unit=product["unit"], quantity=product["quantity"],
        ))
        capture_sale(connection, business_id, transaction_id, product)
    direction = "out" if intent == "expense" else "in"
    for method, amount in (("cash", cash), ("upi", upi)):
        if amount:
            connection.execute(insert(payments).values(
                id=uid(), business_id=business_id, transaction_id=transaction_id,
                method=method, amount_paise=amount, direction=direction, created_at=created,
                verification_status="recorded" if method == "cash" else "pending_verification",
            ))
    connection.execute(insert(ledger), [
        dict(id=uid(), business_id=business_id, transaction_id=transaction_id,
             customer_id=line.customer_id, account=line.account, side=line.side,
             amount_paise=line.amount, line_number=number)
        for number, line in enumerate(lines, 1)
    ])
    connection.execute(insert(audit).values(
        id=uid(), business_id=business_id, transaction_id=transaction_id,
        actor_user_id=actor_id, event_type=audit_event, created_at=created,
    ))
    return receipt(connection, record)


def receipt(connection, record, *, include_reversal=True):
    rows = connection.execute(select(
        payments.c.method, payments.c.amount_paise, payments.c.direction, payments.c.verification_status,
    ).where(payments.c.business_id == record["business_id"],
            payments.c.transaction_id == record["id"]).order_by(payments.c.method)).mappings()
    result = {
        "transaction_id": record["id"], "customer_id": record["customer_id"], "kind": record["kind"],
        "total_paise": record["total_paise"], "credit_paise": record["credit_paise"],
        "occurred_at": timestamp(record["occurred_at"]), "payments": [dict(row) for row in rows],
    }
    product = connection.execute(select(
        transaction_products.c.product_id.label("id"), transaction_products.c.display_name,
        transaction_products.c.unit, transaction_products.c.quantity,
    ).where(transaction_products.c.business_id == record["business_id"],
            transaction_products.c.transaction_id == record["id"])).mappings().one_or_none()
    if product:
        result["product"] = dict(product)
    reversed_at = connection.scalar(select(reversals.c.created_at).where(
        reversals.c.business_id == record["business_id"], reversals.c.transaction_id == record["id"],
    )) if include_reversal else None
    if reversed_at is not None:
        result["reversed_at"] = timestamp(reversed_at)
    return result
