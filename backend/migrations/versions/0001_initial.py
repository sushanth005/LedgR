from alembic import op

from app.migration_guards import protect_rows

from app.schema import metadata

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    metadata.create_all(connection, checkfirst=False)
    for table in ("transactions", "payments", "ledger_entries", "audit_events", "idempotency_records"):
        protect_rows(table)
