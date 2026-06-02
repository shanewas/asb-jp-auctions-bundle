"""Item model tests."""

from datetime import datetime

import pytest

from asb_jp_auctions.item import Item, ItemCondition, SiteName, validate_item


def test_validate_item_ok(fixture_now: datetime) -> None:
    item = Item(
        site=SiteName.YAHOO,
        item_id="k1",
        title="テスト",
        title_romaji=None,
        price_jpy=1000,
        shipping_jpy=None,
        condition=ItemCondition.USED,
        seller_id=None,
        seller_name=None,
        seller_rating=None,
        url="https://example.com",
        thumbnail_url=None,
        bids=None,
        ends_at=None,
        posted_at=None,
        scraped_at=fixture_now,
        raw=None,
    )
    assert validate_item(item) is item


def test_validate_item_negative_price(fixture_now: datetime) -> None:
    item = Item(
        site=SiteName.YAHOO,
        item_id="k1",
        title="テスト",
        title_romaji=None,
        price_jpy=-1,
        shipping_jpy=None,
        condition=ItemCondition.UNKNOWN,
        seller_id=None,
        seller_name=None,
        seller_rating=None,
        url="https://example.com",
        thumbnail_url=None,
        bids=None,
        ends_at=None,
        posted_at=None,
        scraped_at=fixture_now,
        raw=None,
    )
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        validate_item(item)