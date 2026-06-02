"""Mercari JP site adapter (browser preferred, HTTP fallback)."""

from __future__ import annotations

import logging
from collections.abc import AsyncGenerator
from datetime import datetime
from urllib.parse import quote_plus, urlencode

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item, ItemCondition, SiteName
from asb_jp_auctions.parser import parse_mercari_search
from asb_jp_auctions.rate_limit import MERCARI_RATE
from asb_jp_auctions.sites._browser import browser_available, fetch_html

logger = logging.getLogger(__name__)

_BASE = "https://jp.mercari.com"
_REFERER = "https://jp.mercari.com/"

_CONDITION_MAP: dict[ItemCondition, str] = {
    ItemCondition.NEW: "1",
    ItemCondition.LIKE_NEW: "2",
    ItemCondition.USED: "3",
    ItemCondition.FOR_PARTS: "5",
}


class MercariAdapter:
    name = SiteName.MERCARI
    base_url = _BASE
    requires_browser = True

    def __init__(self, http: JpHttpClient, *, browser: object | None = None) -> None:
        self._http = http
        self._browser = browser
        self._use_browser = browser is not None or browser_available()

    def _search_url(
        self,
        query: str,
        *,
        max_price: int | None,
        min_price: int | None,
        condition: ItemCondition | None,
    ) -> str:
        params: dict[str, str] = {
            "keyword": query,
            "status": "on_sale",
        }
        if min_price is not None:
            params["price_min"] = str(min_price)
        if max_price is not None:
            params["price_max"] = str(max_price)
        if condition and condition in _CONDITION_MAP:
            params["item_condition_id[]"] = _CONDITION_MAP[condition]
        return f"{_BASE}/search?{urlencode(params, quote_via=quote_plus)}"

    async def _fetch_page(self, url: str) -> tuple[int, str]:
        if self._use_browser:
            try:
                html = await fetch_html(url, proxy=getattr(self._http, "_proxy", None))
                return 200, html
            except ImportError:
                logger.warning("mercari browser unavailable; falling back to HTTP")
            except Exception:
                logger.exception("mercari browser fetch failed url=%s", url)
        return await self._http.fetch_text(url, referer=_REFERER)

    async def search(
        self,
        query: str,
        *,
        max_price: int | None = None,
        min_price: int | None = None,
        condition: ItemCondition | None = None,
        max_results: int = 100,
    ) -> AsyncGenerator[Item, None]:
        await MERCARI_RATE.acquire()
        url = self._search_url(
            query, max_price=max_price, min_price=min_price, condition=condition
        )
        status, html = await self._fetch_page(url)
        if status in (429, 503):
            logger.warning("mercari search blocked status=%s", status)
            return
        if status != 200:
            logger.warning("mercari search failed status=%s", status)
            return
        scraped_at = datetime.now()
        yielded = 0
        for item in parse_mercari_search(html, scraped_at=scraped_at):
            if yielded >= max_results:
                break
            yield item
            yielded += 1
        logger.info("mercari search query=%r items=%d", query, yielded)

    async def fetch_seller(
        self,
        seller_id: str,
        *,
        max_results: int = 100,
    ) -> AsyncGenerator[Item, None]:
        await MERCARI_RATE.acquire()
        url = f"{_BASE}/user/profile/{seller_id}"
        status, html = await self._fetch_page(url)
        if status != 200:
            return
        count = 0
        scraped_at = datetime.now()
        for item in parse_mercari_search(html, scraped_at=scraped_at):
            if count >= max_results:
                break
            yield item
            count += 1

    async def warm_up(self) -> None:
        pages = [
            _BASE,
            f"{_BASE}/categories",
        ]
        for page in pages:
            await self._fetch_page(page)
        logger.debug("mercari warm_up complete")