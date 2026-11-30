import re
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Query, Request
from pydantic import Field, StrictInt, StringConstraints
from sqlalchemy import insert, select

from .common import Input, Problem, identity, normalized, now, uid
from .database import write
from .number_normalization import AMOUNT, GROUPING, UNITS
from .product_schema import product_names, products
from .schema import MAX_PAISE

router = APIRouter(prefix="/api/v1/products", tags=["products"])
PRODUCT_COLUMNS = (products.c.id, products.c.display_name, products.c.unit, products.c.unit_price_paise)
ProductName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class ProductInput(Input):
    display_name: ProductName
    unit: Literal["g", "ml", "count"]
    unit_price_paise: StrictInt | None = Field(None, ge=1, le=MAX_PAISE)
    aliases: list[ProductName] = Field(default_factory=list, max_length=10)


def create_product(connection, business_id, data):
    names = {normalized(label): label for label in [*data.aliases, data.display_name]}
    if "" in names:
        raise Problem(422, "invalid_product_name", "Enter names containing letters or numbers.")
    if any(normalized(name) == normalized(data.display_name) for name in connection.scalars(
        select(products.c.display_name).where(products.c.business_id == business_id)
    )):
        raise Problem(409, "product_name_in_use", "That product name already exists.")
    product = dict(id=uid(), display_name=data.display_name, unit=data.unit, unit_price_paise=data.unit_price_paise)
    connection.execute(insert(products).values(business_id=business_id, created_at=now(), **product))
    connection.execute(insert(product_names), [
        dict(business_id=business_id, product_id=product["id"], normalized_name=name, display_name=label)
        for name, label in names.items()
    ])
    return {**product, "aliases": data.aliases}


def seed_demo_products(connection, business_id):
    for name, unit, price, aliases in (
        ("Sugar", "g", 5, ["చక్కెర", "चीनी"]),
        ("Rice", "g", 6, ["బియ్యం", "चावल"]),
    ):
        create_product(connection, business_id, ProductInput(
            display_name=name, unit=unit, unit_price_paise=price, aliases=aliases,
        ))


def match_names(text, labels):
    """Return IDs for full normalized phrases, preferring longer overlapping labels."""
    name = normalized(text)
    matches = [(match.start(), match.end(), item_id)
               for item_id, label in labels if label
               for match in re.finditer(r"(?<!\S)" + re.escape(label) + r"(?!\S)", name)]
    return {item_id for start, end, item_id in matches if not any(
        left <= start and end <= right and (left, right) != (start, end)
        for left, right, _ in matches
    )}


def match_products(connection, business_id, text):
    candidates = connection.execute(select(product_names.c.product_id, product_names.c.normalized_name)
                                    .where(product_names.c.business_id == business_id)).all()
    ids = match_names(text, candidates)
    if not ids:
        return []
    return [dict(row) for row in connection.execute(select(*PRODUCT_COLUMNS).where(
        products.c.business_id == business_id, products.c.id.in_(ids),
    ).order_by(products.c.display_name, products.c.id)).mappings()]


REGIONAL = {
    "పావు": "0.25", "అర": "0.5", "డేఢ్": "1.5", "సవా": "1.25",
    "पाव": "0.25", "आधा": "0.5", "डेढ़": "1.5", "सवा": "1.25",
}
QUANTITY = re.compile(
    rf"(?<![\w./])(?<!\d,)([+\-−]?{AMOUNT}|" + "|".join(REGIONAL)
    + r")\s*(" + "|".join(sorted(UNITS, key=len, reverse=True)) + r")(?=\s|[,;.!?।]|$)"
)


def extract_quantity(text):
    """Return base-unit quantity, remaining payment text and a clarification flag."""
    matches = list(QUANTITY.finditer(text))
    if not matches:
        return None, text, False
    money_text = QUANTITY.sub(" ", text)
    if len(matches) != 1:
        return None, money_text, True
    number, unit_name = matches[0].groups()
    unit, multiplier = UNITS[unit_name]
    if len(number) > 15:
        return None, money_text, True
    number = REGIONAL.get(number, number.replace("−", "-"))
    if not GROUPING.fullmatch(number.lstrip("+-").partition(".")[0]):
        return None, money_text, True
    value = Decimal(number.replace(",", "")) * multiplier
    if not 0 < value <= 10**9 or value != value.to_integral_value():
        return None, money_text, True
    return {"quantity": int(value), "unit": unit}, money_text, False


@router.post("", status_code=201)
def add_product(data: ProductInput, request: Request):
    with write(request.app.state.engine) as connection:
        return create_product(connection, identity(connection, request)["id"], data)


@router.get("")
def list_products(request: Request, q: str = Query("", max_length=100),
                  limit: int = Query(20, ge=1, le=100)):
    with request.app.state.engine.connect() as connection:
        business_id = identity(connection, request)["id"]
        query = select(*PRODUCT_COLUMNS).where(products.c.business_id == business_id)
        if q:
            names = select(product_names.c.product_id).where(
                product_names.c.business_id == business_id,
                product_names.c.normalized_name.contains(normalized(q), autoescape=True),
            )
            query = query.where(products.c.id.in_(names))
        return {"items": [dict(row) for row in connection.execute(
            query.order_by(products.c.display_name, products.c.id).limit(limit)).mappings()]}
