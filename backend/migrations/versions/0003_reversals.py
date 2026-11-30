from alembic import op

from app.reversal_schema import reversals

revision = "0003"
down_revision = "0002"


def upgrade():
    reversals.create(op.get_bind())
    for operation in ("UPDATE", "DELETE"):
        op.execute(f"CREATE TRIGGER reversals_no_{operation.lower()} BEFORE {operation} ON reversals "
                   "BEGIN SELECT RAISE(ABORT, 'reversal records are immutable'); END")
