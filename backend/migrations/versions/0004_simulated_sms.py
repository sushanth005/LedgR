from alembic import op

from app.reconciliation_schema import sms_evidence

revision = "0004"
down_revision = "0003"


def upgrade():
    sms_evidence.create(op.get_bind())
