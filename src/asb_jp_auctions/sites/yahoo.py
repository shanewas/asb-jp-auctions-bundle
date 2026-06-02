"""Yahoo Auctions JP site adapter (HTTP mode)."""

from __future__ import annotations

import logging
from collections.abc import AsyncGenerator
from datetime import datetime
from urllib.parse import quote_plus

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item, ItemCondition, SiteName, validate_item
from asb_jp_auctions.parser import parse_yahoo_search
from asb_jp_auctions.rate_limit import YAHOO_RATE

logger = logging.getLogger(__name__)

_SEARCH_URL = (
    "https://auctions.yahoo.co.jp/search/search"
    "?p={query}&va=&ve=&n=100&auccat=&tab_ex=commerce&ei=utf-8"
    "&f=0x1&so=dd&s1=cbids&o1=d&uam="
)
_REFERER = "https://auctions.yahoo.co.jp/"


class YahooAdapter:
    name = SiteName.YAHOO
    base_url = "https://auctions.yahoo.co.jp"
    requires_browser = False

    def __init__(self, http: JpHttpClient) -> None:
        self._http = http

    def _build_url(
        self,
        query: str,
        *,
        max_price: int | None,
        min_price: int | None,
    ) -> str:
        q = quote_plus(query)
        url = _SEARCH_URL.format(query=q)
        if min_price is not None:
            url += f"&b={min_price}"
        if max_price is not None:
            url += f"&e={max_price}"
        return url

    async def search(
        self,
        query: str,
        *,
        max_price: int | None = None,
        min_price: int | None = None,
        condition: ItemCondition | None = None,
        max_results: int = 100,
    ) -> AsyncGenerator[Item, None]:
        del condition  # v0.1: Yahoo filter mapping deferred
        await YAHOO_RATE.acquire()
        url = self._build_url(query, max_price=max_price, min_price=min_price)
        status, html = await self._http.fetch_text(url, referer=_REFERER)
        if status in (429, 503):
            logger.warning("yahoo search blocked status=%s", status)
            return
        if status != 200:
            logger.warning("yahoo search failed status=%s url=%s", status, url)
            return
        scraped_at = datetime.now()
        yielded = 0
        for item in parse_yahoo_search(html, scraped_at=scraped_at):
            if yielded >= max_results:
                break
            yield item
            yielded += 1
        logger.info("yahoo search query=%r items=%d", query, yielded)

    async def fetch_seller(
        self,
        seller_id: str,
        *,
        max_results: int = 100,
    ) -> AsyncGenerator[Item, None]:
        await YAHOO_RATE.acquire()
        url = f"https://auctions.yahoo.co.jp/seller/{seller_id}"
        status, html = await self._http.fetch_text(url, referer=_REFERER)
        if status != 200:
            logger.warning("yahoo seller fetch status=%s seller=%s", status, seller_id)
            return
        count = 0
        scraped_at = datetime.now()
        for item in parse_yahoo_search(html, scraped_at=scraped_at):
            if count >= max_results:
                break
            yield validate_item(
                Item(
                    site=item.site,
                    item_id=item.item_id,
                    title=item.title,
                    title_romaji=item.title_romaji,
                    price_jpy=item.price_jpy,
                    shipping_jpy=item.shipping_jpy,
                    condition=item.condition,
                    seller_id=seller_id,
                    seller_name=item.seller_name,
                    seller_rating=item.seller_rating,
                    url=item.url,
                    thumbnail_url=item.thumbnail_url,
                    bids=item.bids,
                    ends_at=item.ends_at,
                    posted_at=item.posted_at,
                    scraped_at=item.scraped_at,
                    raw=item.raw,
                )
            )
            count += 1

    async def warm_up(self) -> None:
        pages = [
            self.base_url,
            f"{self.base_url}/category/list/",
            f"{self.base_url}/category/23632/",
        ]
        for page in pages[:3]:
            await self._http.fetch_text(page, referer=_REFERER)
        logger.debug("yahoo warm_up complete")