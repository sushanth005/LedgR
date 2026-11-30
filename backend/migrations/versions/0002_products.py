from alembic import op

from app.migration_guards import protect_rows

from app.product_schema import products, product_names, transaction_products

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    for table in (products, product_names, transaction_products):
        table.create(connection)
    protect_rows("transaction_products")
