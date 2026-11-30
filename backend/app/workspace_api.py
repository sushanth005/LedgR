"""Merchant-controlled profile settings and business data export."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import Field
from sqlalchemy import select, update

from .auth import session_view
from .common import Input, identity, now, timestamp
from .database import write
from .inventory_schema import inventory_items, stock_movements
from .product_schema import product_names, products, transaction_products
from .reconciliation_schema import sms_evidence
from .reversal_schema import reversals
from .schema import aliases, audit, businesses, customers, ledger, payments, transactions

router = APIRouter(prefix="/api/v1/workspace", tags=["workspace"])


class Profile(Input):
    business_name: str = Field(min_length=1, max_length=100)
    locale: str = Field(pattern=r"^(en|te|hi)$")


@router.put("/profile")
def update_profile(data: Profile, request: Request):
    with write(request.app.state.engine) as connection:
        business = dict(identity(connection, request))
        connection.execute(update(businesses).where(businesses.c.id == business["id"])
                           .values(name=data.business_name, locale=data.locale))
        return session_view({**business, "name": data.business_name, "locale": data.locale}, business["user_id"])


@router.get("/export")
def export_workspace(request: Request):
    with request.app.state.engine.connect() as connection:
        connection.exec_driver_sql("BEGIN")
        business = identity(connection, request)
        business_id = business["id"]
        tables = (customers, aliases, products, product_names, transactions, transaction_products, payments,
                  ledger, audit, reversals, inventory_items, stock_movements, sms_evidence)
        data = {}
        for table in tables:
            excluded = {"approval_key", "actor_user_id", "source_draft_id"}
            columns = [column for column in table.c if column.name not in excluded]
            rows = connection.execute(select(*columns).where(table.c.business_id == business_id)
                                      .order_by(*table.primary_key.columns)).mappings()
            data[table.name] = [dict(row) for row in rows]
        payload = {"format_version": 1, "exported_at": timestamp(now()),
                   "workspace": session_view(business, None), "data": data}
    return JSONResponse(payload, headers={"Content-Disposition": 'attachment; filename="ledgr-workspace.json"'})
