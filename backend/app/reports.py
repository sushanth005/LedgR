from datetime import date, datetime, time, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Query, Request
from sqlalchemy import and_, case, func, or_, select

from .accounting import RECEIVABLE, receipt
from .common import Problem, identity, scoped
from .schema import customers, ledger, payments, transactions

router = APIRouter(prefix="/api/v1", tags=["reports"])


def business_today(timezone):
    return datetime.now(ZoneInfo(timezone)).date()


def boundaries(start, end, timezone):
    if start and end and start > end:
        raise Problem(422, "invalid_date_range", "The start date must be on or before the end date.")
    tz = ZoneInfo(timezone)
    try:
        lower = int(datetime.combine(start, time.min, tz).timestamp()) if start else None
        upper = int(datetime.combine(end + timedelta(days=1), time.min, tz).timestamp()) if end else None
    except (ValueError, OverflowError, OSError):
        raise Problem(422, "invalid_date_range", "Choose dates within the supported calendar.") from None
    return lower, upper


def dashboard(connection, business, start=None, end=None):
    timezone = business["timezone"]
    if start is None and end is None:
        start = end = business_today(timezone)
    start, end = start or end, end or start
    lower, upper = boundaries(start, end, timezone)
    within = transactions.c.occurred_at >= lower
    amount, account, side = ledger.c.amount_paise, ledger.c.account, ledger.c.side
    debit = side == "debit"
    credit = side == "credit"

    def total(condition, value=amount):
        return func.coalesce(func.sum(case((condition, value), else_=0)), 0)

    row = connection.execute(select(
        total(within & (account == "SALES_REVENUE") & credit).label("sales_paise"),
        total(within & (account == "CASH") & debit).label("cash_collected_paise"),
        total(within & (account == "UPI_RECORDED") & debit).label("upi_collected_paise"),
        total(within & (account == "EXPENSE") & debit).label("expenses_paise"),
        total(account == RECEIVABLE, case((debit, amount), else_=-amount)).label("outstanding_paise"),
        total(within & (account == "CASH"), case((debit, amount), else_=-amount)).label("net_cash_paise"),
        # Every incoming UPI payment in this revision is pending verification.
        total(within & (account == "UPI_RECORDED") & debit).label("upi_pending_paise"),
    ).select_from(ledger.join(transactions, and_(
        ledger.c.business_id == transactions.c.business_id, ledger.c.transaction_id == transactions.c.id,
    ))).where(ledger.c.business_id == business["id"], transactions.c.occurred_at < upper)).mappings().one()
    return {"from": start.isoformat(), "to": end.isoformat(), "timezone": timezone, **row}


@router.get("/dashboard")
def get_dashboard(request: Request, start: date | None = Query(None, alias="from"),
                  end: date | None = Query(None, alias="to")):
    with request.app.state.engine.connect() as connection:
        return dashboard(connection, identity(connection, request), start, end)


@router.get("/transactions")
def list_transactions(
    request: Request, start: date | None = Query(None, alias="from"), end: date | None = Query(None, alias="to"),
    method: str | None = Query(None, pattern="^(cash|upi|credit)$"), customer_id: UUID | None = None,
    cursor: UUID | None = None, limit: int = Query(20, ge=1, le=100),
):
    with request.app.state.engine.connect() as connection:
        connection.exec_driver_sql("BEGIN")
        business = identity(connection, request)
        business_id = business["id"]
        lower, upper = boundaries(start, end, business["timezone"])
        query = select(transactions).where(transactions.c.business_id == business_id)
        if lower is not None:
            query = query.where(transactions.c.occurred_at >= lower)
        if upper is not None:
            query = query.where(transactions.c.occurred_at < upper)
        if customer_id:
            scoped(connection, customers, business_id, str(customer_id))
            query = query.where(transactions.c.customer_id == str(customer_id))
        if method == "credit":
            query = query.where(transactions.c.credit_paise > 0)
        elif method:
            query = query.where(transactions.c.id.in_(select(payments.c.transaction_id).where(
                payments.c.business_id == business_id, payments.c.method == method,
            )))
        if cursor:
            previous = scoped(connection, transactions, business_id, str(cursor))
            previous_time = previous["occurred_at"]
            query = query.where(or_(transactions.c.occurred_at < previous_time,
                                    and_(transactions.c.occurred_at == previous_time,
                                         transactions.c.id < str(cursor))))
        rows = connection.execute(query.order_by(transactions.c.occurred_at.desc(),
                                                  transactions.c.id.desc()).limit(limit + 1)).mappings().all()
        return {"items": [receipt(connection, row) for row in rows[:limit]],
                "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None}


@router.get("/transactions/{transaction_id}")
def get_transaction(transaction_id: UUID, request: Request):
    with request.app.state.engine.connect() as connection:
        business_id = identity(connection, request)["id"]
        return receipt(connection, scoped(connection, transactions, business_id, str(transaction_id)))
