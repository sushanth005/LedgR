import re
from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import AwareDatetime, Field
from sqlalchemy import func, insert, select, update

from .common import Input, Problem, identity, scoped, timestamp, uid
from .database import write
from .parser import MONEY, money_value
from .reconciliation_schema import sms_evidence
from .reversal_schema import reversals
from .schema import payments, transactions

router = APIRouter(prefix="/api/v1/reconciliation", tags=["simulated reconciliation"])
WINDOW_SECONDS = 15 * 60


class Sample(Input):
    message: str = Field(min_length=1, max_length=600)
    received_at: AwareDatetime


class Match(Input):
    payment_id: UUID


def extract_sample(message):
    if (not re.search(r"\bcredited\b", message, re.I)
            or not re.search(r"\bUPI\b", message, re.I)
            or re.search(r"\b(?:debited|otp|pin)\b", message, re.I)):
        raise Problem(422, "unsupported_sample", "Use a synthetic incoming UPI credit message.")
    ref = re.findall(
        r"\b(?:ref(?:erence)?(?:\s+(?:no|number))?|utr)\s*[:#]?\s*"
        r"((?=[A-Z0-9-]*[0-9])[A-Z0-9-]{5,40})(?![\w-])",
        message, re.I,
    )
    amounts = [item for item in MONEY.finditer(message.lower())
               if re.search(r"₹|\binr\b|\brs\.?\b|rupees?", item[0])]
    if len(ref) != 1 or len(amounts) != 1:
        raise Problem(422, "invalid_sample", "Include one INR amount and one UPI reference or UTR containing a digit.")
    try:
        amount = money_value(amounts[0])
    except ValueError:
        amount = 0
    if not amount:
        raise Problem(422, "invalid_sample", "The credit amount must be positive INR.")
    return ref[0].upper(), amount


def candidates(connection, evidence):
    bid = evidence["business_id"]
    used = select(sms_evidence.c.payment_id).where(sms_evidence.c.business_id == bid,
                                                   sms_evidence.c.payment_id.is_not(None))
    reversed_ids = select(reversals.c.transaction_id).where(reversals.c.business_id == bid)
    return [dict(row) for row in connection.execute(select(
        payments.c.id.label("payment_id"), transactions.c.id.label("transaction_id"),
        transactions.c.occurred_at,
    ).join(transactions, transactions.c.id == payments.c.transaction_id).where(
        payments.c.business_id == bid, payments.c.direction == "in", payments.c.method == "upi",
        payments.c.amount_paise == evidence["amount_paise"],
        func.abs(transactions.c.occurred_at - evidence["received_at"]) <= WINDOW_SECONDS,
        payments.c.id.not_in(used), transactions.c.id.not_in(reversed_ids),
    ).order_by(transactions.c.occurred_at.desc(), payments.c.id).limit(25)).mappings()]


def view(connection, record):
    choices = [] if record["payment_id"] else candidates(connection, record)
    state = "simulated_match" if record["payment_id"] else (
        "ambiguous" if len(choices) > 1 else "unmatched")
    if record["payment_id"] and connection.scalar(select(reversals.c.transaction_id).join(
        payments, payments.c.transaction_id == reversals.c.transaction_id,
    ).where(payments.c.id == record["payment_id"], payments.c.business_id == record["business_id"])):
        state = "reversed"
    return {"id": record["id"], "reference": record["reference"], "amount_paise": record["amount_paise"],
            "received_at": timestamp(record["received_at"]), "payment_id": record["payment_id"],
            "status": state, "source": "simulated_sms",
            "candidates": [{**item, "occurred_at": timestamp(item["occurred_at"])} for item in choices]}


@router.get("/sms")
def inbox(request: Request):
    with request.app.state.engine.connect() as connection:
        bid = identity(connection, request)["id"]
        items = connection.execute(select(sms_evidence).where(sms_evidence.c.business_id == bid)
                                   .order_by(sms_evidence.c.received_at.desc()).limit(100)).mappings().all()
        return {"items": [view(connection, row) for row in items], "window_seconds": WINDOW_SECONDS}


@router.post("/sms", status_code=201)
def add_sample(body: Sample, request: Request):
    reference, amount = extract_sample(body.message)
    with write(request.app.state.engine) as connection:
        bid = identity(connection, request)["id"]
        if connection.scalar(select(sms_evidence.c.id).where(
            sms_evidence.c.business_id == bid, sms_evidence.c.reference == reference,
        )):
            raise Problem(409, "duplicate_reference", "This simulated reference already exists.")
        evidence = dict(id=uid(), business_id=bid, reference=reference, amount_paise=amount,
                        received_at=int(body.received_at.timestamp()), payment_id=None)
        choices = candidates(connection, evidence)
        if len(choices) == 1:
            evidence["payment_id"] = choices[0]["payment_id"]
        connection.execute(insert(sms_evidence).values(**evidence))
        return view(connection, evidence)


@router.post("/sms/{evidence_id}/match")
def match_sample(evidence_id: UUID, body: Match, request: Request):
    with write(request.app.state.engine) as connection:
        bid = identity(connection, request)["id"]
        record = scoped(connection, sms_evidence, bid, str(evidence_id))
        payment_id = str(body.payment_id)
        if record["payment_id"] == payment_id:
            return view(connection, record)
        if record["payment_id"] or not any(row["payment_id"] == payment_id for row in candidates(connection, record)):
            raise Problem(409, "match_unavailable", "The payment is no longer available for this simulated match.")
        connection.execute(update(sms_evidence).where(sms_evidence.c.id == record["id"],
                                                       sms_evidence.c.business_id == bid).values(payment_id=payment_id))
        return view(connection, {**record, "payment_id": payment_id})
