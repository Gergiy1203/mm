from datetime import datetime, timedelta

import requests
from sqlalchemy.orm import Session

from . import crud, models
from .config import settings

KEEPA_EPOCH = datetime(2011, 1, 1)
BASE_URL = "https://api.keepa.com/product"
AMAZON_NEW_PRICE_INDEX = 1


def _keepa_minutes_to_datetime(keepa_minutes: int) -> datetime:
    return KEEPA_EPOCH + timedelta(minutes=keepa_minutes)


def _keepa_price_to_float(value: int | None) -> float | None:
    if value is None or value < 0:
        return None
    return value / 100.0


def _fetch_keepa(asin: str) -> dict:
    if not settings.keepa_api_key:
        raise ValueError("KEEPA_API_KEY is not configured")

    params = {
        "key": settings.keepa_api_key,
        "domain": 1,
        "asin": asin,
        "history": 1,
        "stats": 90,
    }
    response = requests.get(BASE_URL, params=params, timeout=20)
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise ValueError(payload["error"].get("message", "Keepa API error"))
    return payload


def _parse_keepa_history(product_name: str, asin: str, payload: dict) -> list[models.PriceHistory]:
    products = payload.get("products") or []
    if not products:
        return []

    product = products[0]
    csv_rows = product.get("csv") or []
    if len(csv_rows) <= AMAZON_NEW_PRICE_INDEX:
        return []

    new_prices = csv_rows[AMAZON_NEW_PRICE_INDEX] or []
    entries: list[models.PriceHistory] = []

    for index in range(0, len(new_prices), 2):
        keepa_time = new_prices[index]
        price_value = new_prices[index + 1] if index + 1 < len(new_prices) else None
        if keepa_time is None:
            continue

        entries.append(
            models.PriceHistory(
                product_name=product_name,
                asin=asin,
                date=_keepa_minutes_to_datetime(int(keepa_time)),
                msrp=None,
                retail=_keepa_price_to_float(price_value),
                source="Keepa",
            )
        )

    return entries


def _store_history(db: Session, entries: list[models.PriceHistory]) -> None:
    for entry in entries:
        db.add(entry)
    db.commit()


def get_or_fetch_history(
    db: Session,
    user_id: int,
    product_name: str,
    asin: str | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
) -> list[dict]:
    query = db.query(models.PriceHistory).filter(models.PriceHistory.product_name == product_name)
    if start:
        query = query.filter(models.PriceHistory.date >= start)
    if end:
        query = query.filter(models.PriceHistory.date <= end)

    rows = query.order_by(models.PriceHistory.date).all()
    if rows:
        return [_serialize_row(row) for row in rows]

    resolved_asin = crud.lookup_asin(db, user_id, product_name, asin)
    if not resolved_asin:
        raise ValueError("ASIN not found. Add ASIN to the product or pass ?asin=B0XXXXXXXX")

    raw = _fetch_keepa(resolved_asin)
    entries = _parse_keepa_history(product_name, resolved_asin, raw)
    if not entries:
        return []

    _store_history(db, entries)
    return get_or_fetch_history(db, user_id, product_name, resolved_asin, start, end)


def _serialize_row(row: models.PriceHistory) -> dict:
    return {
        "id": row.id,
        "product_name": row.product_name,
        "asin": row.asin,
        "date": row.date.isoformat(),
        "msrp": row.msrp,
        "retail": row.retail,
        "source": row.source,
    }
