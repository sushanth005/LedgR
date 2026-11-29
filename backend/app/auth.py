from hashlib import scrypt
from hmac import compare_digest
from secrets import token_bytes, token_urlsafe

from fastapi import APIRouter, Request, Response
from pydantic import Field
from sqlalchemy import delete, insert, select

from .catalog import seed_demo_products
from .common import COOKIE, Input, Problem, digest, identity, normalized, now, uid
from .database import write
from .schema import aliases, businesses, customers, members, sessions, users

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
SESSION_SECONDS = 7 * 86400


class Login(Input):
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=8, max_length=256)


class Registration(Login):
    display_name: str = Field(min_length=1, max_length=100)
    business_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=80)
    locale: str = Field(default="en", pattern=r"^(en|te|hi)(-IN)?$")


def password_hash(password, salt):
    return scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1, maxmem=160*1024*1024).hex()


def session_view(business, user_id):
    return {
        "business_id": business["id"], "business_name": business["name"], "locale": business["locale"],
        "timezone": business["timezone"], "is_demo": business["is_demo"], "user_id": user_id,
    }


def open_session(connection, request, response, business, user_id):
    previous = request.cookies.get(COOKIE)
    if previous:
        connection.execute(delete(sessions).where(sessions.c.token_digest == digest(previous)))
    token = token_urlsafe(32)
    connection.execute(insert(sessions).values(
        token_digest=digest(token), business_id=business["id"], user_id=user_id,
        expires_at=now() + SESSION_SECONDS, created_at=now(),
    ))
    response.set_cookie(
        COOKIE, token, max_age=SESSION_SECONDS, httponly=True,
        samesite="lax", secure=request.url.scheme == "https", path="/api",
    )
    return session_view(business, user_id)


def create_business(connection, name, category, locale, demo):
    record = dict(id=uid(), name=name, category=category, locale=locale,
                  timezone="Asia/Kolkata", is_demo=demo, created_at=now())
    connection.execute(insert(businesses).values(**record))
    return record


@router.post("/register", status_code=201)
def register(data: Registration, request: Request, response: Response):
    email = data.email.casefold()
    salt = token_bytes(16)
    encoded = salt.hex() + ":" + password_hash(data.password, salt)
    with write(request.app.state.engine) as connection:
        if connection.scalar(select(users.c.id).where(users.c.email == email)):
            raise Problem(409, "email_in_use", "Email is already registered.")
        user_id = uid()
        connection.execute(insert(users).values(
            id=user_id, email=email, display_name=data.display_name, password_hash=encoded, created_at=now(),
        ))
        business = create_business(connection, data.business_name, data.category, data.locale, False)
        connection.execute(insert(members).values(business_id=business["id"], user_id=user_id))
        return open_session(connection, request, response, business, user_id)


@router.post("/login")
def login(data: Login, request: Request, response: Response):
    engine = request.app.state.engine
    with engine.connect() as connection:
        record = connection.execute(
            select(users.c.id, users.c.password_hash, businesses.c.id.label("workspace_id"))
            .join(members, members.c.user_id == users.c.id)
            .join(businesses, businesses.c.id == members.c.business_id)
            .where(users.c.email == data.email.casefold())
        ).mappings().one_or_none()
    salt, expected = record["password_hash"].split(":") if record else ("00" * 16, "00" * 64)
    if not compare_digest(password_hash(data.password, bytes.fromhex(salt)), expected) or not record:
        raise Problem(401, "invalid_credentials", "Email or password is incorrect.")
    with write(engine) as connection:
        business = connection.execute(
            select(businesses).where(businesses.c.id == record["workspace_id"])
        ).mappings().one()
        return open_session(connection, request, response, business, record["id"])


@router.post("/demo", status_code=201)
def demo(request: Request, response: Response, data: Input | None = None):
    with write(request.app.state.engine) as connection:
        business = create_business(connection, "LedgR Demo Shop", "kirana", "te", True)
        seed = [
            dict(id=uid(), business_id=business["id"], display_name=name, normalized_name=normalized(name),
                 created_at=now())
            for name in ("Ramesh", "Suresh", "Anita")
        ]
        connection.execute(insert(customers), seed)
        connection.execute(insert(aliases), [
            dict(id=uid(), business_id=business["id"], customer_id=seed[0]["id"],
                 display_name=name, normalized_name=normalized(name), created_at=now())
            for name in ("రమేష్ అన్న", "రమేష్", "रमेश", "Ramesh anna")
        ])
        seed_demo_products(connection, business["id"])
        return open_session(connection, request, response, business, None)


@router.get("/session")
def get_session(request: Request):
    with request.app.state.engine.connect() as connection:
        record = identity(connection, request)
        return session_view(record, record["user_id"])


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response):
    with write(request.app.state.engine) as connection:
        token = request.cookies.get(COOKIE)
        if token:
            connection.execute(delete(sessions).where(sessions.c.token_digest == digest(token)))
    response.delete_cookie(COOKIE, path="/api", httponly=True, samesite="lax",
                           secure=request.url.scheme == "https")
