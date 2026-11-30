from alembic import op

from app.migration_guards import protect_rows

from app.reversal_schema import reversals

revision = "0003"
down_revision = "0002"


def upgrade():
    reversals.create(op.get_bind())
    protect_rows("reversals")
