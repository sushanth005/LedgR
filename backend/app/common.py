import re
import unicodedata
from datetime import UTC, datetime
from time import time
from uuid import uuid4

from fastapi import Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select

from .schema import businesses, sessions


class Problem(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


COOKIE = "ledgr_session"


def now():
    return int(time())


def uid():
    return str(uuid4())


def timestamp(value):
    return datetime.fromtimestamp(value, UTC).isoformat().replace("+00:00", "Z")


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return " ".join("".join(ch if unicodedata.category(ch)[0] in "LMN" else " " for ch in text).split())


def digest(value):
    from hashlib import sha256
    return sha256(value.encode()).hexdigest()


def identity(connection, request: Request):
    token = request.cookies.get(COOKIE)
    if token and re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        row = connection.execute(
            select(businesses, sessions.c.user_id)
            .join(sessions, businesses.c.id == sessions.c.business_id)
            .where(sessions.c.token_digest == digest(token), sessions.c.expires_at > now())
        ).mappings().one_or_none()
        if row and (row["is_demo"] == (row["user_id"] is None)):
            return row
    raise Problem(401, "unauthenticated", "Start a demo or sign in.")


def scoped(connection, table, business_id, row_id):
    row = connection.execute(
        select(table).where(table.c.business_id == business_id, table.c.id == row_id)
    ).mappings().one_or_none()
    if row is None:
        raise Problem(404, "not_found", "Record not found.")
    return row
