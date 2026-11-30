"""Synthetic opening activity for explicitly requested demo workspaces."""

from sqlalchemy import insert, select

from .accounting import post_confirmed
from .common import now, uid
from .inventory import movement
from .inventory_schema import inventory_items
from .number_normalization import normalize_numbers
from .parser import parse_new, preview
from .product_schema import products
from .reconciliation_schema import sms_evidence
from .schema import drafts


def seed_sample_activity(connection, business_id):
    stamp = now()
    sugar = connection.scalar(select(products.c.id).where(
        products.c.business_id == business_id, products.c.display_name == "Sugar",
    ))
    connection.execute(insert(inventory_items).values(
        business_id=business_id, product_id=sugar, low_threshold=1500, purchase_price_paise=3,
    ))
    movement(connection, business_id, sugar, 2000, "adjustment")
    for transcript in (
        "Ramesh sale 1 kilo Sugar, total ₹200, cash ₹50, UPI ₹50, credit ₹100",
        "Ramesh repayment ₹25 cash",
        "Electricity bill ₹120 cash",
    ):
        interpretation = {**parse_new(connection, business_id, normalize_numbers(transcript)), "language": "en"}
        values = preview(connection, business_id, interpretation)
        if values["clarification"]:
            raise RuntimeError("Invalid built-in demo fixture")
        draft_id = uid()
        connection.execute(insert(drafts).values(
            id=draft_id, business_id=business_id, revision=1, status="committed",
            payload={"interpretation": interpretation, "preview": values},
            expires_at=stamp, created_at=stamp, updated_at=stamp,
        ))
        post_confirmed(connection, business_id, None, draft_id, values, audit_event="demo_fixture")
    connection.execute(insert(sms_evidence).values(
        id=uid(), business_id=business_id, reference="LEDGR-DEMO-001",
        amount_paise=5000, received_at=stamp,
    ))
