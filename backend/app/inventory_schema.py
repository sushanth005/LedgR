from sqlalchemy import CheckConstraint, Column, ForeignKeyConstraint, Integer, MetaData, String, Table, UniqueConstraint

from .product_schema import products
from .schema import WIDE_INTEGER, business, identifier, metadata as core

metadata = MetaData()
for name in ("businesses", "transactions"):
    core.tables[name].to_metadata(metadata)
products.to_metadata(metadata)


def product_key():
    return ForeignKeyConstraint(["business_id", "product_id"], ["products.business_id", "products.id"])


inventory_items = Table(
    "inventory_items", metadata, business(), Column("product_id", String(36), primary_key=True),
    Column("low_threshold", Integer, nullable=False), Column("purchase_price_paise", WIDE_INTEGER),
    product_key(),
)
stock_movements = Table(
    "stock_movements", metadata, identifier(), business(), Column("product_id", String(36), nullable=False),
    Column("transaction_id", String(36)), Column("approval_key", String), Column("delta", Integer, nullable=False),
    Column("reason", String, nullable=False), Column("created_at", WIDE_INTEGER, nullable=False),
    CheckConstraint("delta != 0 AND delta BETWEEN -1000000000 AND 1000000000"),
    UniqueConstraint("business_id", "approval_key"), UniqueConstraint("transaction_id", "reason"),
    product_key(),
    ForeignKeyConstraint(["business_id", "transaction_id"], ["transactions.business_id", "transactions.id"]),
)
