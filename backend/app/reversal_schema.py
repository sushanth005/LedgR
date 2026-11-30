from sqlalchemy import Column, ForeignKeyConstraint, Integer, String, Table, UniqueConstraint

from .schema import business, metadata as core
from sqlalchemy import MetaData

metadata = MetaData()
for name in ("businesses", "transactions"):
    core.tables[name].to_metadata(metadata)

REVERSAL_LINE_OFFSET = 100
reversals = Table(
    "reversals", metadata, business(), Column("transaction_id", String(36), primary_key=True),
    Column("approval_key", String, nullable=False), Column("created_at", Integer, nullable=False),
    UniqueConstraint("business_id", "approval_key"),
    ForeignKeyConstraint(["business_id", "transaction_id"], ["transactions.business_id", "transactions.id"]),
)
