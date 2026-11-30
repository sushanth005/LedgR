from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Header, Request
from sqlalchemy import insert, select

from .accounting import balance, receipt
from .common import Input, Problem, identity, now, scoped, uid
from .database import write
from .inventory import compensate_sale
from .reversal_schema import REVERSAL_LINE_OFFSET, reversals
from .schema import audit, ledger, transactions

router = APIRouter(prefix="/api/v1/transactions", tags=["reversals"])


class ReversalApproval(Input):
    approval: Literal["reverse"]


def reversal_options(connection, business_id):
    posted = select(reversals.c.transaction_id).where(reversals.c.business_id == business_id)
    rows = connection.execute(select(transactions).where(
        transactions.c.business_id == business_id, transactions.c.id.not_in(posted),
    ).order_by(transactions.c.occurred_at.desc(), transactions.c.id.desc()).limit(10)).mappings()
    return [receipt(connection, item) for item in rows]


@router.post("/{transaction_id}/reverse")
def reverse(transaction_id: UUID, data: ReversalApproval, request: Request,
            key: str = Header(alias="Idempotency-Key", min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")):
    with write(request.app.state.engine) as connection:
        business = identity(connection, request)
        business_id = business["id"]
        original = scoped(connection, transactions, business_id, str(transaction_id))
        recorded = connection.execute(select(reversals).where(
            reversals.c.business_id == business_id, reversals.c.transaction_id == original["id"],
        )).mappings().one_or_none()
        if recorded:
            if recorded["approval_key"] == key:
                return receipt(connection, original)
            raise Problem(409, "already_reversed", "This transaction was already reversed.")
        if connection.scalar(select(reversals.c.transaction_id).where(
            reversals.c.business_id == business_id, reversals.c.approval_key == key,
        )):
            raise Problem(409, "idempotency_conflict", "That approval key belongs to another reversal.")
        if original["credit_paise"] and original["credit_paise"] > balance(connection, business_id, original["customer_id"]):
            raise Problem(409, "insufficient_receivable", "Resolve repayments against this credit before reversing it.")
        lines = connection.execute(select(ledger).where(
            ledger.c.business_id == business_id, ledger.c.transaction_id == original["id"],
        )).mappings().all()
        if not lines:
            raise Problem(409, "missing_postings", "The original ledger postings are unavailable.")
        created = now()
        connection.execute(insert(reversals).values(
            business_id=business_id, transaction_id=original["id"], approval_key=key, created_at=created,
        ))
        connection.execute(insert(ledger), [
            {**line, "id": uid(), "side": "credit" if line["side"] == "debit" else "debit",
             "line_number": line["line_number"] + REVERSAL_LINE_OFFSET}
            for line in lines
        ])
        compensate_sale(connection, business_id, original["id"])
        connection.execute(insert(audit).values(
            id=uid(), business_id=business_id, transaction_id=original["id"],
            actor_user_id=business["user_id"], event_type="transaction_reversed", created_at=created,
        ))
        return receipt(connection, original)
