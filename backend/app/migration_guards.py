"""Dialect-specific guards for the immutable tables in the existing revisions."""
from alembic import op


def protect_rows(table, *, sqlite_trigger_prefix=None):
    if op.get_bind().dialect.name == "postgresql":
        op.execute("""
            CREATE OR REPLACE FUNCTION ledgr_reject_posted_write() RETURNS trigger
            LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'posted records are immutable' USING ERRCODE = '23514';
            END;
            $$
        """)
        op.execute(f"CREATE TRIGGER {table}_immutable BEFORE UPDATE OR DELETE ON {table} "
                   "FOR EACH ROW EXECUTE FUNCTION ledgr_reject_posted_write()")
    else:
        prefix = sqlite_trigger_prefix or table
        for operation in ("UPDATE", "DELETE"):
            op.execute(f"CREATE TRIGGER {prefix}_no_{operation.lower()} BEFORE {operation} ON {table} "
                       "BEGIN SELECT RAISE(ABORT, 'posted records are immutable'); END")
