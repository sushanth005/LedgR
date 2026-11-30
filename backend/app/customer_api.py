from fastapi import APIRouter, Query, Request
from pydantic import Field, StrictBool
from sqlalchemy import BigInteger, cast, func, insert, or_, select, update

from .accounting import RECEIVABLE, receipt, signed_receivable
from .common import Input, Problem, identity, normalized, now, scoped, uid
from .database import write
from .schema import aliases, customers, ledger, transactions

router = APIRouter(prefix="/api/v1/customers", tags=["customers"])


class CustomerInput(Input):
    display_name: str = Field(min_length=1, max_length=100)


class AliasInput(Input):
    alias: str = Field(min_length=1, max_length=100)
    confirmed: StrictBool


def insert_customer(connection, business_id, display_name):
    customer_id = uid()
    connection.execute(insert(customers).values(
        id=customer_id, business_id=business_id, display_name=display_name,
        normalized_name=normalized(display_name), created_at=now(),
    ))
    return customer_id


def customer_query(business_id):
    balances = select(ledger.c.customer_id, cast(func.sum(signed_receivable()), BigInteger).label("outstanding_paise")).where(
        ledger.c.business_id == business_id, ledger.c.account == RECEIVABLE,
    ).group_by(ledger.c.customer_id).subquery()
    return select(customers.c.id, customers.c.display_name,
                  func.coalesce(balances.c.outstanding_paise, 0).label("outstanding_paise")).outerjoin(
        balances, balances.c.customer_id == customers.c.id,
    ).where(customers.c.business_id == business_id)


@router.post("", status_code=201)
def create_customer(data: CustomerInput, request: Request):
    name = normalized(data.display_name)
    if not name:
        raise Problem(422, "invalid_name", "Enter a name containing letters or numbers.")
    with write(request.app.state.engine) as connection:
        business_id = identity(connection, request)["id"]
        if connection.scalar(select(aliases.c.id).where(
            aliases.c.business_id == business_id, aliases.c.normalized_name == name,
        )):
            raise Problem(409, "alias_in_use", "That name is already assigned as a confirmed alias.")
        customer_id = insert_customer(connection, business_id, data.display_name)
        return {"id": customer_id, "display_name": data.display_name, "outstanding_paise": 0}


@router.get("")
def list_customers(request: Request, q: str = Query("", max_length=100),
                   cursor: str | None = Query(None, max_length=36), limit: int = Query(20, ge=1, le=100)):
    with request.app.state.engine.connect() as connection:
        business_id = identity(connection, request)["id"]
        query = customer_query(business_id)
        if q:
            name = normalized(q)
            if not name:
                return {"items": [], "next_cursor": None}
            alias_match = select(aliases.c.customer_id).where(
                aliases.c.business_id == business_id, aliases.c.normalized_name.contains(name, autoescape=True),
            )
            query = query.where(or_(customers.c.normalized_name.contains(name, autoescape=True),
                                    customers.c.id.in_(alias_match)))
        if cursor:
            query = query.where(customers.c.id > cursor)
        rows = connection.execute(query.order_by(customers.c.id).limit(limit + 1)).mappings().all()
        return {"items": [dict(row) for row in rows[:limit]],
                "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None}


@router.get("/{customer_id}")
def get_customer(customer_id: str, request: Request):
    with request.app.state.engine.connect() as connection:
        business_id = identity(connection, request)["id"]
        scoped(connection, customers, business_id, customer_id)
        result = dict(connection.execute(customer_query(business_id).where(
            customers.c.id == customer_id)).mappings().one())
        result["aliases"] = list(connection.scalars(select(aliases.c.display_name).where(
            aliases.c.business_id == business_id, aliases.c.customer_id == customer_id,
        ).order_by(aliases.c.normalized_name)))
        recent = connection.execute(select(transactions).where(
            transactions.c.business_id == business_id, transactions.c.customer_id == customer_id,
        ).order_by(transactions.c.occurred_at.desc(), transactions.c.id.desc()).limit(10)).mappings()
        result["recent_transactions"] = [receipt(connection, row) for row in recent]
        return result


@router.put("/{customer_id}")
def rename_customer(customer_id: str, data: CustomerInput, request: Request):
    name = normalized(data.display_name)
    if not name:
        raise Problem(422, "invalid_name", "Enter a name containing letters or numbers.")
    with write(request.app.state.engine) as connection:
        business_id = identity(connection, request)["id"]
        scoped(connection, customers, business_id, customer_id)
        conflict = connection.scalar(select(aliases.c.id).where(
            aliases.c.business_id == business_id, aliases.c.normalized_name == name,
            aliases.c.customer_id != customer_id,
        ))
        if conflict:
            raise Problem(409, "alias_in_use", "That name is assigned to another customer.")
        connection.execute(update(customers).where(
            customers.c.business_id == business_id, customers.c.id == customer_id,
        ).values(display_name=data.display_name, normalized_name=name))
        return dict(connection.execute(customer_query(business_id).where(
            customers.c.id == customer_id,
        )).mappings().one())


@router.post("/{customer_id}/aliases", status_code=201)
def create_alias(customer_id: str, data: AliasInput, request: Request):
    name = normalized(data.alias)
    if not name or not data.confirmed:
        raise Problem(422, "alias_confirmation_required", "Confirm a valid customer alias.")
    with write(request.app.state.engine) as connection:
        business_id = identity(connection, request)["id"]
        scoped(connection, customers, business_id, customer_id)
        owner = connection.execute(select(aliases.c.customer_id, aliases.c.display_name).where(
            aliases.c.business_id == business_id, aliases.c.normalized_name == name,
        )).one_or_none()
        conflicting_name = connection.scalar(select(customers.c.id).where(
            customers.c.business_id == business_id, customers.c.normalized_name == name,
            customers.c.id != customer_id,
        ).limit(1))
        if (owner and owner.customer_id != customer_id) or conflicting_name:
            raise Problem(409, "alias_in_use", "That name is assigned to another customer.")
        if owner:
            return {"customer_id": customer_id, "alias": owner.display_name, "confirmed": True}
        connection.execute(insert(aliases).values(id=uid(), business_id=business_id, customer_id=customer_id,
                                                  display_name=data.alias, normalized_name=name, created_at=now()))
        return {"customer_id": customer_id, "alias": data.alias, "confirmed": True}
