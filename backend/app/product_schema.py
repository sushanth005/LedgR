"""Catalog and immutable product annotations introduced by Alembic revision 0002."""
from sqlalchemy import CheckConstraint, Column, ForeignKeyConstraint, Integer, MetaData, String, Table, UniqueConstraint

from .schema import WIDE_INTEGER, businesses, transactions, identifier, business, positive

metadata = MetaData()
businesses.to_metadata(metadata)
transactions.to_metadata(metadata)

products = Table(
    "products", metadata, identifier(), business(),
    Column("display_name", String, nullable=False), Column("unit", String, nullable=False),
    Column("unit_price_paise", WIDE_INTEGER), Column("created_at", WIDE_INTEGER, nullable=False),
    CheckConstraint("unit IN ('g','ml','count')"), positive("unit_price_paise"),
    UniqueConstraint("business_id", "id"),
)
product_names = Table(
    "product_names", metadata, Column("business_id", String(36), primary_key=True),
    Column("product_id", String(36), primary_key=True), Column("normalized_name", String, primary_key=True),
    Column("display_name", String, nullable=False),
    ForeignKeyConstraint(["business_id", "product_id"], ["products.business_id", "products.id"]),
)
transaction_products = Table(
    "transaction_products", metadata, Column("transaction_id", String(36), primary_key=True), business(),
    Column("product_id", String(36), nullable=False), Column("display_name", String, nullable=False),
    Column("unit", String, nullable=False), Column("quantity", Integer),
    CheckConstraint("quantity BETWEEN 1 AND 1000000000"), CheckConstraint("unit IN ('g','ml','count')"),
    ForeignKeyConstraint(["business_id", "transaction_id"], ["transactions.business_id", "transactions.id"]),
    ForeignKeyConstraint(["business_id", "product_id"], ["products.business_id", "products.id"]),
)
