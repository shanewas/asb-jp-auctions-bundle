"""HTML parsing utilities (Japanese-safe, UTF-8)."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Iterator
from datetime import datetime
from urllib.parse import urljoin

from selectolax.parser import HTMLParser

from asb_jp_auctions.item import Item, ItemCondition, SiteName, validate_item

logger = logging.getLogger(__name__)

_YAHOO_BASE = "https://auctions.yahoo.co.jp"
_MERCARI_BASE = "https://jp.mercari.com"

_PRICE_RE = re.compile(r"[\d,]+")
_ITEM_ID_RE = re.compile(r"/auction/([a-zA-Z0-9]+)")
_MERCARI_ID_RE = re.compile(r"/item/([a-zA-Z0-9]+)")


def _parse_jpy(text: str) -> int:
    digits = _PRICE_RE.findall(text.replace("円", "").replace("¥", "").replace(",", ""))
    if not digits:
        return 0
    return int(digits[0].replace(",", ""))


def _now_fallback(scraped_at: datetime | None) -> datetime:
    return scraped_at or datetime(2020, 1, 1, 0, 0, 0)


def parse_yahoo_search(
    html: str,
    *,
    scraped_at: datetime | None = None,
) -> Iterator[Item]:
    """Parse Yahoo Auctions search results HTML."""
    tree = HTMLParser(html)
    products = tree.css("li.Product")
    if not products:
        products = tree.css(".Product")
    ts = _now_fallback(scraped_at)
    for node in products:
        link = node.css_first("a.Product__titleLink") or node.css_first("a[href*='auction']")
        if link is None:
            continue
        href = link.attributes.get("href", "")
        if not href:
            continue
        title_node = node.css_first(".Product__title") or link
        title = title_node.text(strip=True) if title_node else ""
        if not title:
            continue
        match = _ITEM_ID_RE.search(href)
        item_id = match.group(1) if match else href.rsplit("/", 1)[-1]
        price_node = node.css_first(".Product__priceValue") or node.css_first(".Product__price")
        price = _parse_jpy(price_node.text()) if price_node else 0
        thumb_node = node.css_first("img")
        thumb = thumb_node.attributes.get("src") if thumb_node else None
        seller_node = node.css_first(".Product__seller")
        seller_name = seller_node.text(strip=True) if seller_node else None
        bid_node = node.css_first(".Product__bid")
        bids: int | None = None
        if bid_node:
            bid_text = bid_node.text(strip=True)
            nums = _PRICE_RE.findall(bid_text)
            bids = int(nums[0]) if nums else None
        ends_node = node.css_first(".Product__time")
        ends_at: datetime | None = None
        if ends_node:
            ends_raw = ends_node.attributes.get("data-end") or ends_node.text(strip=True)
            if ends_raw and ends_raw.isdigit():
                ends_at = datetime.fromtimestamp(int(ends_raw))
        url = href if href.startswith("http") else urljoin(_YAHOO_BASE, href)
        item = Item(
            site=SiteName.YAHOO,
            item_id=item_id,
            title=title,
            title_romaji=None,
            price_jpy=price,
            shipping_jpy=None,
            condition=ItemCondition.UNKNOWN,
            seller_id=None,
            seller_name=seller_name,
            seller_rating=None,
            url=url,
            thumbnail_url=thumb,
            bids=bids,
            ends_at=ends_at,
            posted_at=None,
            scraped_at=ts,
            raw=None,
        )
        yield validate_item(item)
    logger.debug("yahoo search parsed nodes=%d", len(products))


def parse_yahoo_item(
    html: str,
    item_id: str,
    *,
    scraped_at: datetime | None = None,
) -> Item | None:
    """Parse Yahoo Auctions item detail page."""
    tree = HTMLParser(html)
    title_node = tree.css_first("h1") or tree.css_first(".ProductTitle__text")
    if title_node is None:
        return None
    title = title_node.text(strip=True)
    price_node = tree.css_first(".Price__value") or tree.css_first('[class*="Price"]')
    price = _parse_jpy(price_node.text()) if price_node else 0
    cond_node = tree.css_first(".ItemCondition") or tree.css_first('[class*="condition"]')
    condition = _map_yahoo_condition(cond_node.text(strip=True) if cond_node else "")
    seller_node = tree.css_first(".Seller__name") or tree.css_first('[class*="Seller"]')
    seller_name = seller_node.text(strip=True) if seller_node else None
    ship_node = tree.css_first(".Postage__value")
    shipping = _parse_jpy(ship_node.text()) if ship_node else None
    ts = _now_fallback(scraped_at)
    url = f"https://page.auctions.yahoo.co.jp/jp/auction/{item_id}"
    return validate_item(
        Item(
            site=SiteName.YAHOO,
            item_id=item_id,
            title=title,
            title_romaji=None,
            price_jpy=price,
            shipping_jpy=shipping,
            condition=condition,
            seller_id=None,
            seller_name=seller_name,
            seller_rating=None,
            url=url,
            thumbnail_url=None,
            bids=None,
            ends_at=None,
            posted_at=None,
            scraped_at=ts,
            raw=None,
        )
    )


def _map_yahoo_condition(text: str) -> ItemCondition:
    t = text.lower()
    if "新品" in text or "new" in t:
        return ItemCondition.NEW
    if "未使用" in text or "like" in t:
        return ItemCondition.LIKE_NEW
    if "ジャンク" in text or "parts" in t:
        return ItemCondition.FOR_PARTS
    if "中古" in text or "used" in t:
        return ItemCondition.USED
    return ItemCondition.UNKNOWN


def parse_mercari_search(
    html: str,
    *,
    scraped_at: datetime | None = None,
) -> Iterator[Item]:
    """Parse Mercari search — HTML cards or __NEXT_DATA__ JSON."""
    ts = _now_fallback(scraped_at)
    items = list(_parse_mercari_next_data(html, scraped_at=ts))
    if items:
        yield from items
        return
    tree = HTMLParser(html)
    cards = tree.css("li[data-testid='item-cell']") or tree.css("mer-item")
    if not cards:
        cards = tree.css('[class*="ItemCell"]')
    for node in cards:
        link = node.css_first("a[href*='/item/']")
        if link is None:
            continue
        href_raw = link.attributes.get("href") or ""
        if not href_raw:
            continue
        href = str(href_raw)
        match = _MERCARI_ID_RE.search(href)
        if not match:
            continue
        item_id = match.group(1)
        title_node = node.css_first('[data-testid="thumbnail-item-name"]') or node.css_first("span")
        title = title_node.text(strip=True) if title_node else item_id
        price_node = node.css_first('[data-testid="price"]') or node.css_first('[class*="price"]')
        price = _parse_jpy(price_node.text()) if price_node else 0
        thumb_node = node.css_first("img")
        thumb = thumb_node.attributes.get("src") if thumb_node else None
        url = href if href.startswith("http") else urljoin(_MERCARI_BASE, href)
        yield validate_item(
            Item(
                site=SiteName.MERCARI,
                item_id=item_id,
                title=title,
                title_romaji=None,
                price_jpy=price,
                shipping_jpy=None,
                condition=ItemCondition.UNKNOWN,
                seller_id=None,
                seller_name=None,
                seller_rating=None,
                url=url,
                thumbnail_url=thumb,
                bids=None,
                ends_at=None,
                posted_at=None,
                scraped_at=ts,
                raw=None,
            )
        )


def _parse_mercari_next_data(html: str, *, scraped_at: datetime) -> Iterator[Item]:
    marker = '<script id="__NEXT_DATA__" type="application/json">'
    start = html.find(marker)
    if start < 0:
        return
    start += len(marker)
    end = html.find("</script>", start)
    if end < 0:
        return
    try:
        data = json.loads(html[start:end])
    except json.JSONDecodeError:
        logger.warning("mercari __NEXT_DATA__ json decode failed")
        return
    page_props = data.get("props", {}).get("pageProps", {})
    items_data = page_props.get("searchResult", {}).get("items", [])
    if not items_data:
        items_data = page_props.get("items", [])
    if not items_data:
        single = page_props.get("item")
        if isinstance(single, dict):
            items_data = [single]
    for raw in items_data:
        if not isinstance(raw, dict):
            continue
        item_id = str(raw.get("id", ""))
        if not item_id:
            continue
        name = str(raw.get("name", item_id))
        price = int(raw.get("price", 0) or 0)
        thumb = raw.get("thumbnails", [None])
        thumbnail_url = thumb[0] if isinstance(thumb, list) and thumb else raw.get("thumbnail")
        raw.get("status", "")
        url = f"{_MERCARI_BASE}/item/{item_id}"
        yield validate_item(
            Item(
                site=SiteName.MERCARI,
                item_id=item_id,
                title=name,
                title_romaji=None,
                price_jpy=price,
                shipping_jpy=None,
                condition=ItemCondition.UNKNOWN,
                seller_id=str(raw.get("sellerId", "")) or None,
                seller_name=None,
                seller_rating=None,
                url=url,
                thumbnail_url=str(thumbnail_url) if thumbnail_url else None,
                bids=None,
                ends_at=None,
                posted_at=None,
                scraped_at=scraped_at,
                raw=raw,
            )
        )


def parse_mercari_item(
    html: str,
    item_id: str,
    *,
    scraped_at: datetime | None = None,
) -> Item | None:
    """Parse Mercari item detail page."""
    ts = _now_fallback(scraped_at)
    for item in _parse_mercari_next_data(html, scraped_at=ts):
        if item.item_id == item_id:
            return item
    tree = HTMLParser(html)
    title_node = tree.css_first("h1") or tree.css_first('[data-testid="name"]')
    if title_node is None:
        return None
    title = title_node.text(strip=True)
    price_node = tree.css_first('[data-testid="price"]')
    price = _parse_jpy(price_node.text()) if price_node else 0
    url = f"{_MERCARI_BASE}/item/{item_id}"
    return validate_item(
        Item(
            site=SiteName.MERCARI,
            item_id=item_id,
            title=title,
            title_romaji=None,
            price_jpy=price,
            shipping_jpy=None,
            condition=ItemCondition.UNKNOWN,
            seller_id=None,
            seller_name=None,
            seller_rating=None,
            url=url,
            thumbnail_url=None,
            bids=None,
            ends_at=None,
            posted_at=None,
            scraped_at=ts,
            raw=None,
        )
    )


# Contract selectors — tests fail loudly if these disappear
MERCARI_SEARCH_SELECTORS = (
    "li[data-testid='item-cell']",
    "mer-item",
    "__NEXT_DATA__",
)
YAHOO_SEARCH_SELECTORS = ("li.Product", ".Product__titleLink")