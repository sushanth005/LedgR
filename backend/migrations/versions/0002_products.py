from alembic import op

from app.product_schema import products, product_names, transaction_products

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    for table in (products, product_names, transaction_products):
        table.create(connection)
    for operation in ("UPDATE", "DELETE"):
        op.execute(
            f"CREATE TRIGGER transaction_products_no_{operation.lower()} BEFORE {operation} ON transaction_products "
            "BEGIN SELECT RAISE(ABORT, 'posted records are immutable'); END"
        )
