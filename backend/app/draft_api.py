import json
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Header, Request, Response
from pydantic import Field, StrictInt, StringConstraints, model_validator
from sqlalchemy import insert, select, update

from .accounting import post_confirmed, receipt
from .common import Input, Problem, digest, identity, normalized, now, scoped, uid
from .customer_api import insert_customer
from .database import write
from .number_normalization import normalize_numbers
from .parser import APPROVALS, CANCELLATIONS, correction, parse_new, preview, select_product
from .product_schema import products
from .schema import aliases, customers, drafts, idempotency, transactions
from .voice_queries import answer, classify_query
from .voice_text import language, speak

router = APIRouter(prefix="/api/v1/drafts", tags=["drafts"])
DRAFT_LIFETIME = 24 * 3600
OPERATION = "confirm_draft"
TranscriptText = Annotated[str, StringConstraints(strip_whitespace=False, min_length=1, max_length=1000, pattern=r"\S")]


class Transcript(Input):
    transcript: TranscriptText
    locale: Literal["en", "en-IN", "hi", "hi-IN", "te", "te-IN"] | None = None
    query_customer_id: UUID | None = None
    query_product_id: UUID | None = None


class Revision(Input):
    revision: StrictInt = Field(ge=1, le=2**31 - 1)


class Turn(Revision):
    transcript: TranscriptText | None = None
    customer_id: UUID | None = None
    product_id: UUID | None = None
    new_customer_name: str | None = Field(None, min_length=1, max_length=100)
    replace: bool = False

    @model_validator(mode="after")
    def one_input(self):
        if sum(value is not None for value in
               (self.transcript, self.customer_id, self.product_id, self.new_customer_name)) != 1:
            raise ValueError("Send exactly one transcript, customer selection, product selection or new customer name.")
        if self.replace and self.transcript is None:
            raise ValueError("A complete restatement requires a transcript.")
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


def draft_view(record, values):
    status = record["status"]
    if status in {"awaiting_confirmation", "clarification_required"} and record["expires_at"] <= now():
        status = "expired"
    lang = record["payload"]["interpretation"].get("language", "en")
    phrase = {
        "expired": "expired", "cancelled": "cancelled", "committed": "saved",
        "clarification_required": "clarify", "awaiting_confirmation": "review",
    }[status]
    speech_values = {"paise": values["total_paise"], "detail": values["clarification"]}
    if status == "awaiting_confirmation" and values.get("credit_paise") and values.get("customer_name"):
        phrase = "review_credit"
        speech_values.update(name=values["customer_name"], credit_paise=values["credit_paise"])
    if status == "clarification_required":
        code = values.get("clarification_code")
        if code in {"customer_required", "product_required"}:
            phrase = "select"
            speech_values["entity"] = "customer" if code == "customer_required" else "product"
        elif code in {"amount_required", "amount_clarification", "payment_required", "product_quantity",
                      "invalid_split", "insufficient_receivable"}:
            phrase = code
    return {"kind": "draft", "id": record["id"], "revision": record["revision"], "status": status,
            **values, "speech": speak(lang, phrase, **speech_values)}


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


def attach_named_customer(connection, business_id, interpretation, display_name):
    if interpretation["intent"] != "sale" or interpretation["customer_id"]:
        raise Problem(422, "customer_creation_unavailable", "Add a new customer to an unresolved sale draft.")
    name = normalized(display_name)
    if not name:
        raise Problem(422, "invalid_name", "Enter a name containing letters or numbers.")
    alias_ids = select(aliases.c.customer_id).where(
        aliases.c.business_id == business_id, aliases.c.normalized_name == name,
    )
    matches = [dict(row) for row in connection.execute(
        select(customers.c.id, customers.c.display_name).where(
            customers.c.business_id == business_id,
            (customers.c.normalized_name == name) | customers.c.id.in_(alias_ids),
        ).order_by(customers.c.id)
    ).mappings()]
    if len(matches) > 1:
        return {**interpretation, "customer_needed": True, "candidates": matches}
    customer_id = matches[0]["id"] if matches else insert_customer(connection, business_id, display_name)
    return {**interpretation, "customer_id": customer_id, "candidates": []}


@router.post("", status_code=201)
def create(data: Transcript, request: Request, response: Response):
    engine = request.app.state.engine
    lang = language(data.transcript, data.locale)
    prepared = normalize_numbers(data.transcript)
    if query := classify_query(prepared.text):
        if ((data.query_customer_id and query[0] not in {"outstanding_credit", "customer_history", "payment_reminder"})
                or (data.query_product_id and query[0] != "product_price")):
            raise Problem(422, "invalid_query_selection", "Select a record for the matching business query.")
        with engine.connect() as connection:
            connection.exec_driver_sql("BEGIN")
            business = identity(connection, request)
            response.status_code = 200
            return answer(connection, business, data.transcript, query, lang,
                          customer_id=data.query_customer_id, product_id=data.query_product_id)
    if data.query_customer_id or data.query_product_id:
        raise Problem(422, "invalid_query_selection", "Select a record for the matching business query.")
    with write(engine) as connection:
        business = identity(connection, request)
        payload = parse_new(connection, business["id"], prepared)
        if payload.get("kind") == "inquiry":
            response.status_code = 200
            return {**payload, "speech": speak(lang, "advance_unavailable" if
                                              payload["intent"] == "advance_unavailable" else "unavailable")}
        payload["language"] = lang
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
        elif data.new_customer_name is not None:
            interpretation = attach_named_customer(connection, business_id, interpretation, data.new_customer_name)
        elif data.product_id:
            if interpretation["intent"] != "sale":
                raise Problem(422, "invalid_product", "Products can only be attached to sales.")
            product = scoped(connection, products, business_id, str(data.product_id))
            interpretation = select_product(interpretation, [{
                field: product[field] for field in ("id", "display_name", "unit", "unit_price_paise")
            }])
        else:
            prepared = normalize_numbers(data.transcript)
            words = normalized(prepared.original)
            if words in CANCELLATIONS and not data.replace:
                return cancel_record(connection, record)
            if query := classify_query(prepared.text, correction=True):
                if data.replace:
                    raise Problem(422, "restate_transaction", "Restate the complete transaction.")
                return {**answer(connection, business, data.transcript, query, language(data.transcript)),
                        "draft": draft_view(record, record["payload"]["preview"])}
            if data.replace:
                replacement = parse_new(connection, business_id, prepared)
                if replacement.get("intent") != interpretation["intent"]:
                    raise Problem(422, "restate_transaction", "Restate a transaction of the same type.")
                interpretation = {**replacement, "language": interpretation.get("language", "en")}
            else:
                interpretation = correction(connection, business_id, interpretation, prepared)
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
        return cancel_record(connection, record)


def cancel_record(connection, record):
    record = save_draft(connection, record, revision=record["revision"] + 1, status="cancelled")
    return draft_view(record, record["payload"]["preview"])


def confirmation_view(record, result):
    lang = record["payload"]["interpretation"].get("language", "en")
    return {**result, "speech": speak(lang, "saved", paise=result["total_paise"])}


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
            record = scoped(connection, drafts, business_id, str(draft_id))
            transaction = scoped(connection, transactions, business_id, prior["transaction_id"])
            return confirmation_view(record, receipt(connection, transaction, include_reversal=False))

        record = scoped(connection, drafts, business_id, str(draft_id))
        active(record, data.revision)
        if data.approval.source == "transcript" and (
                normalized(data.approval.text) not in APPROVALS
                or any(mark in data.approval.text for mark in "?？؟")
        ):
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
        return confirmation_view(record, result)
