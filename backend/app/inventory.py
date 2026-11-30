from uuid import UUID
from typing import Literal

from fastapi import APIRouter, Header, Query, Request
from pydantic import Field, StrictInt
from sqlalchemy import and_, func, insert, select, update

from .catalog import PRODUCT_COLUMNS
from .common import Input, Problem, identity, normalized, now, scoped, timestamp, uid
from .database import write
from .inventory_schema import inventory_items, stock_movements
from .product_schema import product_names, products
from .schema import MAX_PAISE

router = APIRouter(prefix="/api/v1/inventory", tags=["inventory"])
MAX_STOCK = 10**9


class Settings(Input):
    low_threshold: StrictInt = Field(ge=0, le=MAX_STOCK)
    purchase_price_paise: StrictInt | None = Field(None, ge=1, le=MAX_PAISE)
    unit_price_paise: StrictInt | None = Field(None, ge=1, le=MAX_PAISE)


class StockApproval(Input):
    delta: StrictInt = Field(ge=-MAX_STOCK, le=MAX_STOCK)
    approval: Literal["adjust_stock"]


def inventory_query(business_id):
    stock = select(stock_movements.c.product_id, func.sum(stock_movements.c.delta).label("quantity")).where(
        stock_movements.c.business_id == business_id).group_by(stock_movements.c.product_id).subquery()
    return select(
        *PRODUCT_COLUMNS, inventory_items.c.low_threshold, inventory_items.c.purchase_price_paise,
        func.coalesce(stock.c.quantity, 0).label("quantity"),
    ).outerjoin(inventory_items, and_(inventory_items.c.business_id == business_id,
                                     inventory_items.c.product_id == products.c.id)
    ).outerjoin(stock, stock.c.product_id == products.c.id).where(products.c.business_id == business_id)


def inventory_rows(connection, business_id, low_only=False):
    query = inventory_query(business_id)
    if low_only:
        query = query.subquery()
        query = select(query).where(query.c.quantity <= query.c.low_threshold)
    return [dict(row) for row in connection.execute(query).mappings()]


def stock_level(connection, business_id, product_id):
    return connection.scalar(select(func.coalesce(func.sum(stock_movements.c.delta), 0)).where(
        stock_movements.c.business_id == business_id, stock_movements.c.product_id == product_id,
    ))


def is_tracked(connection, business_id, product_id):
    return connection.scalar(select(inventory_items.c.product_id).where(
        inventory_items.c.business_id == business_id, inventory_items.c.product_id == product_id,
    )) is not None


def movement(connection, business_id, product_id, delta, reason, *, transaction_id=None, key=None):
    if not delta:
        raise Problem(422, "invalid_quantity", "Enter a nonzero stock adjustment.")
    if not 0 <= stock_level(connection, business_id, product_id) + delta <= MAX_STOCK:
        raise Problem(409, "stock_out_of_range", "Stock would fall below zero or exceed the supported limit.")
    row = dict(id=uid(), business_id=business_id, product_id=product_id, delta=delta,
               reason=reason, transaction_id=transaction_id, approval_key=key, created_at=now())
    connection.execute(insert(stock_movements).values(**row))
    return row


def capture_sale(connection, business_id, transaction_id, product):
    if product and is_tracked(connection, business_id, product["id"]):
        if not product["quantity"]:
            raise Problem(422, "quantity_required", "Enter a quantity for the tracked product.")
        movement(connection, business_id, product["id"], -product["quantity"], "sale", transaction_id=transaction_id)


def compensate_sale(connection, business_id, transaction_id):
    original = connection.execute(select(stock_movements).where(
        stock_movements.c.business_id == business_id, stock_movements.c.transaction_id == transaction_id,
        stock_movements.c.reason == "sale",
    )).mappings().one_or_none()
    if original:
        movement(connection, business_id, original["product_id"], -original["delta"], "reversal",
                 transaction_id=transaction_id)


def movement_view(row):
    return {column: row[column] for column in ("id", "product_id", "delta", "reason", "transaction_id")} | {
        "occurred_at": timestamp(row["created_at"]),
    }


@router.get("")
def list_inventory(request: Request, q: str = Query('', max_length=100)):
    with request.app.state.engine.connect() as connection:
        bid = identity(connection, request)["id"]
        if not q:
            return {"items": inventory_rows(connection, bid)}
        name = normalized(q)
        if not name:
            return {"items": []}
        matches = select(product_names.c.product_id).where(
            product_names.c.business_id == bid,
            product_names.c.normalized_name.contains(name, autoescape=True),
        )
        rows = connection.execute(inventory_query(bid).where(products.c.id.in_(matches))).mappings()
        return {"items": [dict(row) for row in rows]}


@router.get("/{product_id}/movements")
def history(product_id: UUID, request: Request):
    with request.app.state.engine.connect() as connection:
        bid = identity(connection, request)["id"]
        item = scoped(connection, products, bid, str(product_id))
        aliases = list(connection.scalars(select(product_names.c.display_name).where(
            product_names.c.business_id == bid, product_names.c.product_id == item["id"],
            product_names.c.display_name != item["display_name"],
        )))
        rows = connection.execute(select(stock_movements).where(
            stock_movements.c.business_id == bid, stock_movements.c.product_id == item["id"],
        ).order_by(stock_movements.c.created_at.desc(), stock_movements.c.id.desc()).limit(100)).mappings()
        return {"items": [movement_view(row) for row in rows], "aliases": aliases}


@router.put("/{product_id}/settings")
def settings(product_id: UUID, body: Settings, request: Request):
    with write(request.app.state.engine) as connection:
        bid = identity(connection, request)["id"]
        item = scoped(connection, products, bid, str(product_id))
        settings_values = body.model_dump(exclude={"unit_price_paise"})
        if is_tracked(connection, bid, item["id"]):
            connection.execute(update(inventory_items).where(
                inventory_items.c.business_id == bid, inventory_items.c.product_id == item["id"],
            ).values(**settings_values))
        else:
            connection.execute(insert(inventory_items).values(business_id=bid, product_id=item["id"], **settings_values))
        connection.execute(update(products).where(products.c.id == item["id"], products.c.business_id == bid)
                           .values(unit_price_paise=body.unit_price_paise))
        return dict(connection.execute(inventory_query(bid).where(products.c.id == item["id"])).mappings().one())


@router.post("/{product_id}/movements")
def adjust(product_id: UUID, body: StockApproval, request: Request,
           key: str = Header(alias="Idempotency-Key", min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")):
    with write(request.app.state.engine) as connection:
        bid = identity(connection, request)["id"]
        product = scoped(connection, products, bid, str(product_id))
        if not is_tracked(connection, bid, product["id"]):
            raise Problem(409, "stock_tracking_disabled", "Enable inventory tracking first.")
        prior = connection.execute(select(stock_movements).where(
            stock_movements.c.business_id == bid, stock_movements.c.approval_key == key,
        )).mappings().one_or_none()
        if prior:
            if prior["product_id"] != product["id"] or prior["delta"] != body.delta:
                raise Problem(409, "idempotency_conflict", "This approval key was used for another adjustment.")
            return movement_view(prior)
        return movement_view(movement(connection, bid, product["id"], body.delta, "adjustment", key=key))
