from alembic import op

from app.migration_guards import protect_rows

from app.inventory_schema import inventory_items, stock_movements

revision = "0005"
down_revision = "0004"


def upgrade():
    inventory_items.create(op.get_bind())
    stock_movements.create(op.get_bind())
    protect_rows("stock_movements", sqlite_trigger_prefix="stock")
