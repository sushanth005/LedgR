"""Frozen revision 0001 table definitions. Add future changes in a new migration."""
from sqlalchemy import (
    JSON, BigInteger, Boolean, CheckConstraint, Column, ForeignKey, ForeignKeyConstraint, Index,
    Integer, MetaData, String, Table, UniqueConstraint,
)

metadata = MetaData()
MAX_PAISE = 10**12
WIDE_INTEGER = BigInteger().with_variant(Integer(), "sqlite")


def identifier():
    return Column("id", String(36), primary_key=True)


def business():
    return Column("business_id", ForeignKey("businesses.id"), nullable=False)


def owned(name, target, nullable=False):
    return (
        Column(name, String(36), nullable=nullable),
        ForeignKeyConstraint(["business_id", name], [f"{target}.business_id", f"{target}.id"]),
    )


def positive(name):
    return CheckConstraint(f"{name} BETWEEN 1 AND {MAX_PAISE}")


businesses = Table(
    "businesses", metadata, identifier(), Column("name", String, nullable=False),
    Column("category", String, nullable=False), Column("locale", String, nullable=False),
    Column("timezone", String, nullable=False), Column("is_demo", Boolean, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False),
)
users = Table(
    "users", metadata, identifier(), Column("email", String, unique=True, nullable=False),
    Column("display_name", String, nullable=False), Column("password_hash", String, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False),
)
members = Table(
    "business_members", metadata, Column("business_id", ForeignKey("businesses.id"), primary_key=True),
    Column("user_id", ForeignKey("users.id"), primary_key=True),
)
sessions = Table(
    "sessions", metadata, Column("token_digest", String(64), primary_key=True), business(),
    Column("user_id", String(36)), Column("expires_at", WIDE_INTEGER, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False),
    ForeignKeyConstraint(["business_id", "user_id"], ["business_members.business_id", "business_members.user_id"]),
)
customers = Table(
    "customers", metadata, identifier(), business(), Column("display_name", String, nullable=False),
    Column("normalized_name", String, nullable=False), Column("created_at", WIDE_INTEGER, nullable=False),
    UniqueConstraint("business_id", "id"), Index("ix_customer_name", "business_id", "normalized_name"),
)
aliases = Table(
    "customer_aliases", metadata, identifier(), business(), *owned("customer_id", "customers"),
    Column("display_name", String, nullable=False), Column("normalized_name", String, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False),
    UniqueConstraint("business_id", "normalized_name"),
)
drafts = Table(
    "voice_drafts", metadata, identifier(), business(), Column("status", String, nullable=False),
    Column("revision", Integer, nullable=False), Column("payload", JSON, nullable=False),
    Column("expires_at", WIDE_INTEGER, nullable=False), Column("created_at", WIDE_INTEGER, nullable=False),
    Column("updated_at", WIDE_INTEGER, nullable=False), CheckConstraint("revision >= 1"),
    CheckConstraint("status IN ('clarification_required','awaiting_confirmation','cancelled','committed')"),
    UniqueConstraint("business_id", "id"), Index("ix_draft_status", "business_id", "status"),
)
transactions = Table(
    "transactions", metadata, identifier(), business(), *owned("source_draft_id", "voice_drafts"),
    *owned("customer_id", "customers", nullable=True), Column("kind", String, nullable=False),
    Column("total_paise", WIDE_INTEGER, nullable=False), Column("credit_paise", WIDE_INTEGER, nullable=False),
    Column("currency", String, nullable=False), Column("occurred_at", WIDE_INTEGER, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False), positive("total_paise"),
    CheckConstraint("credit_paise BETWEEN 0 AND total_paise"),
    CheckConstraint("currency = 'INR'"),
    CheckConstraint("kind IN ('sale','repayment','expense')"),
    CheckConstraint("kind NOT IN ('repayment') AND credit_paise = 0 OR customer_id IS NOT NULL"),
    CheckConstraint("kind = 'sale' OR credit_paise = 0"),
    UniqueConstraint("business_id", "id"), UniqueConstraint("business_id", "source_draft_id"),
    Index("ix_transaction_time", "business_id", "occurred_at", "id"),
    Index("ix_transaction_customer", "business_id", "customer_id", "occurred_at"),
)
payments = Table(
    "payments", metadata, identifier(), business(), *owned("transaction_id", "transactions"),
    Column("method", String, nullable=False), Column("amount_paise", WIDE_INTEGER, nullable=False),
    Column("direction", String, nullable=False), Column("verification_status", String, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False), positive("amount_paise"),
    CheckConstraint("direction IN ('in','out')"),
    CheckConstraint("(method = 'cash' AND verification_status = 'recorded') OR "
                    "(method = 'upi' AND verification_status = 'pending_verification')"),
    UniqueConstraint("business_id", "transaction_id", "method"),
)
ledger = Table(
    "ledger_entries", metadata, identifier(), business(), *owned("transaction_id", "transactions"),
    *owned("customer_id", "customers", nullable=True), Column("account", String, nullable=False),
    Column("side", String, nullable=False), Column("amount_paise", WIDE_INTEGER, nullable=False),
    Column("line_number", Integer, nullable=False), positive("amount_paise"),
    CheckConstraint("side IN ('debit','credit')"),
    CheckConstraint("account IN ('CASH','UPI_RECORDED','CUSTOMER_RECEIVABLE','SALES_REVENUE','EXPENSE')"),
    CheckConstraint("account != 'CUSTOMER_RECEIVABLE' OR customer_id IS NOT NULL"),
    UniqueConstraint("business_id", "transaction_id", "line_number"),
    Index("ix_ledger_receivable", "business_id", "account", "customer_id"),
)
idempotency = Table(
    "idempotency_records", metadata,
    Column("business_id", ForeignKey("businesses.id"), primary_key=True),
    Column("operation", String, primary_key=True), Column("key", String, primary_key=True),
    Column("request_hash", String, nullable=False), Column("created_at", WIDE_INTEGER, nullable=False),
    *owned("transaction_id", "transactions"),
)
audit = Table(
    "audit_events", metadata, identifier(), business(), *owned("transaction_id", "transactions"),
    Column("actor_user_id", String(36)), Column("event_type", String, nullable=False),
    Column("created_at", WIDE_INTEGER, nullable=False),
    ForeignKeyConstraint(["business_id", "actor_user_id"], ["business_members.business_id", "business_members.user_id"]),
)
