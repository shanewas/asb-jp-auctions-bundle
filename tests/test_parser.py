"""Parser tests against fixtures."""

from datetime import datetime

from asb_jp_auctions.item import SiteName
from asb_jp_auctions.parser import (
    MERCARI_SEARCH_SELECTORS,
    parse_mercari_item,
    parse_mercari_search,
    parse_yahoo_item,
    parse_yahoo_search,
)


def test_yahoo_search_fixture(yahoo_search_html: str, fixture_now: datetime) -> None:
    items = list(parse_yahoo_search(yahoo_search_html, scraped_at=fixture_now))
    assert len(items) >= 3
    assert items[0].site == SiteName.YAHOO
    assert "セイコー" in items[0].title
    assert items[0].price_jpy == 18500


def test_yahoo_item_fixture(yahoo_item_html: str, fixture_now: datetime) -> None:
    item = parse_yahoo_item(yahoo_item_html, "k123456789", scraped_at=fixture_now)
    assert item is not None
    assert item.condition.value == "used"
    assert item.shipping_jpy == 800


def test_mercari_search_fixture(mercari_search_html: str, fixture_now: datetime) -> None:
    items = list(parse_mercari_search(mercari_search_html, scraped_at=fixture_now))
    assert len(items) >= 2
    assert items[0].site == SiteName.MERCARI
    assert items[0].item_id == "m12345678901"


def test_mercari_item_fixture(mercari_item_html: str, fixture_now: datetime) -> None:
    item = parse_mercari_item(mercari_item_html, "m12345678901", scraped_at=fixture_now)
    assert item is not None
    assert item.price_jpy == 15000


def test_mercari_contract_selectors_present(mercari_search_html: str) -> None:
    for sel in MERCARI_SEARCH_SELECTORS:
        if sel == "__NEXT_DATA__":
            assert sel in mercari_search_html
        else:
            assert sel in mercari_search_html or "item-cell" in mercari_search_html


def test_yahoo_contract_selectors_present(yahoo_search_html: str) -> None:
    assert 'class="Product"' in yahoo_search_html
    assert "Product__titleLink" in yahoo_search_html