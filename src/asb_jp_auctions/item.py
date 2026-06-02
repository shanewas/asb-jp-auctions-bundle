"""Public data model for auction listings."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class SiteName(str, Enum):
    YAHOO = "yahoo"
    MERCARI = "mercari"


class ItemCondition(str, Enum):
    NEW = "new"
    LIKE_NEW = "like_new"
    USED = "used"
    FOR_PARTS = "for_parts"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class Item:
    site: SiteName
    item_id: str
    title: str
    title_romaji: str | None
    price_jpy: int
    shipping_jpy: int | None
    condition: ItemCondition
    seller_id: str | None
    seller_name: str | None
    seller_rating: float | None
    url: str
    thumbnail_url: str | None
    bids: int | None
    ends_at: datetime | None
    posted_at: datetime | None
    scraped_at: datetime
    raw: dict[str, object] | None


class ItemSchema(BaseModel):
    """Pydantic validation mirror for Item."""

    model_config = ConfigDict(frozen=True)

    site: SiteName
    item_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    title_romaji: str | None = None
    price_jpy: int = Field(ge=0)
    shipping_jpy: int | None = Field(default=None, ge=0)
    condition: ItemCondition
    seller_id: str | None = None
    seller_name: str | None = None
    seller_rating: float | None = Field(default=None, ge=0.0, le=5.0)
    url: str = Field(min_length=1)
    thumbnail_url: str | None = None
    bids: int | None = Field(default=None, ge=0)
    ends_at: datetime | None = None
    posted_at: datetime | None = None
    scraped_at: datetime
    raw: dict[str, object] | None = None


def validate_item(item: Item) -> Item:
    """Validate an Item via pydantic; returns the same instance if valid."""
    ItemSchema.model_validate(
        {
            "site": item.site,
            "item_id": item.item_id,
            "title": item.title,
            "title_romaji": item.title_romaji,
            "price_jpy": item.price_jpy,
            "shipping_jpy": item.shipping_jpy,
            "condition": item.condition,
            "seller_id": item.seller_id,
            "seller_name": item.seller_name,
            "seller_rating": item.seller_rating,
            "url": item.url,
            "thumbnail_url": item.thumbnail_url,
            "bids": item.bids,
            "ends_at": item.ends_at,
            "posted_at": item.posted_at,
            "scraped_at": item.scraped_at,
            "raw": item.raw,
        }
    )
    return item