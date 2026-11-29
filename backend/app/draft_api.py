import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response
from pydantic import Field, StrictInt, model_validator
from sqlalchemy import insert, select, update

from .accounting import post_confirmed, receipt
from .common import Input, Problem, digest, identity, normalized, now, scoped, uid
from .database import write
from .parser import APPROVALS, correction, inquiry, parse_new, preview
from .reports import dashboard
from .schema import customers, drafts, idempotency, transactions

router = APIRouter(prefix="/api/v1/drafts", tags=["drafts"])
DRAFT_LIFETIME = 24 * 3600
OPERATION = "confirm_draft"


class Transcript(Input):
    transcript: str = Field(min_length=1, max_length=1000)


class Revision(Input):
    revision: StrictInt = Field(ge=1, le=2**31 - 1)


class Turn(Revision):
    transcript: str | None = Field(None, min_length=1, max_length=1000)
    customer_id: UUID | None = None

    @model_validator(mode="after")
    def one_input(self):
        if (self.transcript is None) == (self.customer_id is None):
            raise ValueError("Send either a transcript or a customer selection.")
        return self


class Approval(Input):
    source: Literal["transcript", "button"]
    text: str | None = Field(None, min_length=1, max_length=1000)

    @model_validator(mode="after")
    def source_fields(self):
        if (self.source == "transcript") != (self.text is not None):
            raise ValueError("Include text only for transcript approval.")
        return self


class Confirmation(Revision):
    approval: Approval


def issue_view(connection, business, result):
    if result["intent"] == "today_sales":
        result["data"] = dashboard(connection, business)
    return result


def draft_view(record, values):
    status = record["status"]
    if status in {"awaiting_confirmation", "clarification_required"} and record["expires_at"] <= now():
        status = "expired"
    return {"kind": "draft", "id": record["id"], "revision": record["revision"], "status": status, **values}


def status_for(values):
    return "clarification_required" if values["clarification"] else "awaiting_confirmation"


def active(record, revision):
    if record["revision"] != revision:
        raise Problem(409, "stale_draft", "Refresh and review the updated draft.")
    if record["status"] in {"cancelled", "committed"} or record["expires_at"] <= now():
        raise Problem(409, "terminal_draft", "This draft is closed or has expired.")


def save_draft(connection, record, **changes):
    connection.execute(update(drafts).where(
        drafts.c.business_id == record["business_id"], drafts.c.id == record["id"],
    ).values(updated_at=now(), **changes))
    return {**record, **changes}


@router.post("", status_code=201)
def create(data: Transcript, request: Request, response: Response):
    with write(request.app.state.engine) as connection:
        business = identity(connection, request)
        payload = parse_new(connection, business["id"], data.transcript)
        if payload.get("kind") == "inquiry":
            response.status_code = 200
            return issue_view(connection, business, payload)
        values = preview(connection, business["id"], payload)
        created = now()
        # Persist the reviewed values separately from the editable interpretation.
        record = dict(id=uid(), business_id=business["id"], status=status_for(values), revision=1,
                      payload={"interpretation": payload, "preview": values},
                      created_at=created, updated_at=created, expires_at=created + DRAFT_LIFETIME)
        connection.execute(insert(drafts).values(**record))
        return draft_view(record, values)


@router.get("/{draft_id}")
def get_draft(draft_id: UUID, request: Request):
    with request.app.state.engine.connect() as connection:
        business = identity(connection, request)
        record = scoped(connection, drafts, business["id"], str(draft_id))
        return draft_view(record, record["payload"]["preview"])


@router.post("/{draft_id}/turns")
def turn(draft_id: UUID, data: Turn, request: Request):
    with write(request.app.state.engine) as connection:
        business = identity(connection, request)
        business_id = business["id"]
        record = scoped(connection, drafts, business_id, str(draft_id))
        active(record, data.revision)
        interpretation = dict(record["payload"]["interpretation"])
        if data.customer_id:
            customer = scoped(connection, customers, business_id, str(data.customer_id))
            interpretation.update(customer_id=customer["id"], candidates=[])
        else:
            result = inquiry(data.transcript)
            if result:
                return {**issue_view(connection, business, result),
                        "draft": draft_view(record, record["payload"]["preview"])}
            interpretation = correction(connection, business_id, interpretation, data.transcript)
        values = preview(connection, business_id, interpretation)
        record = save_draft(connection, record, revision=record["revision"] + 1, status=status_for(values),
                            payload={"interpretation": interpretation, "preview": values})
        return draft_view(record, values)


@router.post("/{draft_id}/cancel")
def cancel(draft_id: UUID, data: Revision, request: Request):
    with write(request.app.state.engine) as connection:
        business = identity(connection, request)
        record = scoped(connection, drafts, business["id"], str(draft_id))
        active(record, data.revision)
        record = save_draft(connection, record, revision=record["revision"] + 1, status="cancelled")
        return draft_view(record, record["payload"]["preview"])


@router.post("/{draft_id}/confirm", status_code=201)
def confirm(draft_id: UUID, data: Confirmation, request: Request, response: Response,
            key: str = Header(alias="Idempotency-Key", min_length=1, max_length=128,
                              pattern=r"^[A-Za-z0-9._:-]+$")):
    request_hash = digest(json.dumps([str(draft_id), data.model_dump(mode="json")], sort_keys=True))
    with write(request.app.state.engine) as connection:
        business = identity(connection, request)
        business_id = business["id"]
        prior = connection.execute(select(idempotency).where(
            idempotency.c.business_id == business_id, idempotency.c.operation == OPERATION, idempotency.c.key == key,
        )).mappings().one_or_none()
        if prior:
            if prior["request_hash"] != request_hash:
                raise Problem(409, "idempotency_conflict", "This key was used for a different approval.")
            response.status_code = 200
            return receipt(connection, scoped(connection, transactions, business_id, prior["transaction_id"]))

        record = scoped(connection, drafts, business_id, str(draft_id))
        active(record, data.revision)
        if data.approval.source == "transcript" and normalized(data.approval.text) not in APPROVALS:
            raise Problem(422, "approval_required", "Use an explicit affirmative confirmation.")
        if record["status"] != "awaiting_confirmation":
            raise Problem(409, "draft_not_ready", "Resolve the draft's clarifications before approval.")
        result = post_confirmed(connection, business_id, business["user_id"], record["id"],
                                record["payload"]["preview"])
        save_draft(connection, record, status="committed")
        connection.execute(insert(idempotency).values(
            business_id=business_id, operation=OPERATION, key=key, request_hash=request_hash,
            transaction_id=result["transaction_id"], created_at=now(),
        ))
        return result
