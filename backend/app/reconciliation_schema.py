from sqlalchemy import Column, ForeignKeyConstraint, MetaData, String, Table, UniqueConstraint

from .schema import WIDE_INTEGER, business, identifier, metadata as core

metadata = MetaData()
for name in ("businesses", "payments"):
    core.tables[name].to_metadata(metadata)

sms_evidence = Table(
    "simulated_sms_evidence", metadata, identifier(), business(),
    Column("reference", String, nullable=False), Column("amount_paise", WIDE_INTEGER, nullable=False),
    Column("received_at", WIDE_INTEGER, nullable=False), Column("payment_id", String(36)),
    UniqueConstraint("business_id", "reference"), UniqueConstraint("payment_id"),
    ForeignKeyConstraint(["payment_id"], ["payments.id"]),
)
