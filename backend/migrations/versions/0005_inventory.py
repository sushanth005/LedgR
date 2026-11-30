from alembic import op

from app.inventory_schema import inventory_items, stock_movements

revision = "0005"
down_revision = "0004"


def upgrade():
    inventory_items.create(op.get_bind())
    stock_movements.create(op.get_bind())
    for operation in ("UPDATE", "DELETE"):
        op.execute(f"CREATE TRIGGER stock_no_{operation.lower()} BEFORE {operation} ON stock_movements "
                   "BEGIN SELECT RAISE(ABORT, 'stock movements are immutable'); END")
