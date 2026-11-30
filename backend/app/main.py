import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from .auth import router as auth_router
from .catalog import router as catalog_router
from .common import Problem
from .customer_api import router as customer_router
from .database import initialize, make_engine
from .draft_api import router as draft_router
from .reports import router as report_router
from .reversal_api import router as reversal_router
from .reconciliation_api import router as reconciliation_router
from .inventory import router as inventory_router
from .workspace_api import router as workspace_router


def error(status, code, message, **details):
    return JSONResponse({"error": {"code": code, "message": message, **details}}, status_code=status)


def create_app(db_path=None):
    public_origin = os.getenv("LEDGR_PUBLIC_ORIGIN")
    database_url = os.getenv("DATABASE_URL") if db_path is None else None
    if db_path is None and os.getenv("RENDER") == "true" and (not database_url or not public_origin):
        raise ValueError("Render requires DATABASE_URL and LEDGR_PUBLIC_ORIGIN.")
    if public_origin:
        origin = urlsplit(public_origin)
        if (origin.scheme != "https" or not origin.hostname or origin.username is not None
                or public_origin != f"https://{origin.netloc}" or any(char.isspace() for char in public_origin)):
            raise ValueError("LEDGR_PUBLIC_ORIGIN must be an HTTPS origin without a path.")
        origin.port  # Validate an optional port at startup.

    @asynccontextmanager
    async def lifespan(app):
        default = Path(__file__).resolve().parents[1] / "data" / "ledgr.sqlite3"
        engine = make_engine(db_path or os.getenv("LEDGR_DB_PATH", str(default)), database_url=database_url)
        try:
            initialize(engine)
            app.state.engine = engine
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="LedgR", lifespan=lifespan, openapi_url="/api/openapi.json",
                  docs_url="/api/docs", redoc_url=None)
    app.state.public_origin = public_origin
    app.include_router(auth_router)
    app.include_router(customer_router)
    app.include_router(catalog_router)
    app.include_router(draft_router)
    app.include_router(report_router)
    app.include_router(reversal_router)
    app.include_router(reconciliation_router)
    app.include_router(inventory_router)
    app.include_router(workspace_router)
    if public_origin:
        app.add_middleware(
            CORSMiddleware, allow_origins=[public_origin], allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Content-Type", "Idempotency-Key"],
        )

    @app.middleware("http")
    async def same_origin(request, call_next):
        if request.url.path.startswith("/api/") and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            expected = public_origin or f"{request.url.scheme}://{request.url.netloc}"
            if (origin and origin != expected) or request.headers.get("sec-fetch-site") == "cross-site":
                return error(403, "origin_rejected", "Use the same origin as the API.")
            # Accept explicit JSON and bodyless non-browser calls, but reject HTML form submissions.
            content_type = request.headers.get("content-type", "").partition(";")[0]
            if content_type and content_type != "application/json":
                return error(415, "unsupported_media_type", "Use application/json.")
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(Problem)
    async def domain_error(_, exc):
        return error(exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_, exc):
        fields = [{"field": ".".join(map(str, item["loc"])), "message": item["msg"]}
                  for item in exc.errors()]
        return error(422, "invalid_input", "Review the request fields.", field_errors=fields)

    @app.exception_handler(OperationalError)
    async def storage_error(_, exc):
        return error(503, "storage_unavailable", "Storage is unavailable. Retry shortly.")

    @app.get("/api/health")
    def health(request: Request):
        with request.app.state.engine.connect() as connection:
            if connection.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() != "0005":
                raise Problem(503, "schema_unavailable", "Database schema is unavailable.")
            connection.exec_driver_sql("SELECT id FROM businesses LIMIT 1")
            connection.exec_driver_sql("SELECT id FROM products LIMIT 1")
        return {"status": "ok"}

    return app


app = create_app()
