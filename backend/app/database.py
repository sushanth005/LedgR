from contextlib import contextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, event, make_url
from sqlalchemy.exc import ArgumentError

# Keep PostgreSQL writes serialized just as BEGIN IMMEDIATE does for SQLite.
# The lock is shared with migrations and released automatically at transaction end.
WRITE_LOCK = 0x4C45444752


def make_engine(path, *, database_url=None):
    if database_url is not None:
        try:
            url = make_url(database_url)
        except ArgumentError:
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URL with a host.") from None
        if url.drivername not in {"postgres", "postgresql", "postgresql+psycopg"} or not url.host:
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URL with a host.")
        url = url.set(drivername="postgresql+psycopg").update_query_dict({
            "sslmode": "verify-full",
            "sslrootcert": url.query.get("sslrootcert", "system"),
        })
        return create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=2,
                             connect_args={"connect_timeout": 10}, hide_parameters=True)

    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create("sqlite", database=str(path)), hide_parameters=True)

    @event.listens_for(engine, "connect")
    def configure(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=5000")

    return engine


@contextmanager
def write(engine):
    with engine.begin() as connection:
        if engine.dialect.name == "sqlite":
            connection.exec_driver_sql("BEGIN IMMEDIATE")
        else:
            connection.exec_driver_sql("SET LOCAL lock_timeout = '5s'")
            connection.exec_driver_sql(f"SELECT pg_advisory_xact_lock({WRITE_LOCK})")
        yield connection


@contextmanager
def snapshot(engine):
    with engine.connect() as connection:
        if engine.dialect.name == "sqlite":
            connection.exec_driver_sql("BEGIN")
        else:
            connection.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        yield connection


def initialize(engine):
    if engine.dialect.name == "sqlite":
        with engine.connect() as connection:
            connection.exec_driver_sql("PRAGMA journal_mode=WAL")
    with write(engine) as connection:
        config = Config()
        config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
