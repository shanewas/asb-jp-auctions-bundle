"""Main Watcher API — search, watch, seller monitor."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any

from asb_jp_auctions.cooldown import CooldownManager, CooldownRules
from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item, ItemCondition, SiteName, validate_item
from asb_jp_auctions.persona import load_persona, run_warm_up
from asb_jp_auctions.sites import get_adapter
from asb_jp_auctions.sites.base import SiteAdapter

logger = logging.getLogger(__name__)


class Watcher:
    """Drop-in monitor for Japanese auction sites (read-only v0.1)."""

    def __init__(
        self,
        proxy: str | None = None,
        persona: str = "default",
        warm_up: bool = True,
        cooldown_rules: dict[str, int] | None = None,
    ) -> None:
        persona_path = None if persona == "default" else persona
        self._persona = load_persona(persona_path)
        self._proxy = proxy or self._persona.proxy
        self._warm_up_enabled = warm_up and self._persona.warm_up_enabled
        rules = CooldownRules()
        if cooldown_rules:
            rules = CooldownRules(
                after_n_listings=cooldown_rules.get("after_n_listings", rules.after_n_listings),
                after_n_listings_s=cooldown_rules.get(
                    "after_n_listings_s", rules.after_n_listings_s
                ),
                on_429_s=cooldown_rules.get("on_429", rules.on_429_s),
                on_503_s=cooldown_rules.get("on_503", rules.on_503_s),
                on_captcha_s=cooldown_rules.get("on_captcha", rules.on_captcha_s),
            )
        self._cooldown = CooldownManager(rules=rules)
        self._http: JpHttpClient | None = None
        self._adapters: dict[SiteName, SiteAdapter] = {}
        self._warmed = False

    async def __aenter__(self) -> Watcher:
        self._http = JpHttpClient(
            proxy=self._proxy,
            extra_headers=self._persona.extra_headers,
        )
        await self._http.__aenter__()
        for site in SiteName:
            self._adapters[site] = get_adapter(site, http_client=self._http)
        if self._warm_up_enabled and not self._warmed:
            await run_warm_up(
                list(self._adapters.values()),
                duration_s=self._persona.warm_up_duration_s,
            )
            self._warmed = True
        return self

    async def __aexit__(self, *exc: object) -> None:
        if self._http is not None:
            await self._http.close()
            self._http = None

    def _sites(self, sites: list[SiteName] | None) -> list[SiteName]:
        return sites if sites is not None else list(SiteName)

    async def search(
        self,
        query: str,
        *,
        max_price: int | None = None,
        min_price: int | None = None,
        condition: ItemCondition | None = None,
        sites: list[SiteName] | None = None,
        max_results: int = 100,
    ) -> AsyncIterator[Item]:
        await self._cooldown.wait_if_needed()
        per_site = max(1, max_results // max(1, len(self._sites(sites))))
        for site in self._sites(sites):
            adapter = self._adapters[site]
            count = 0
            async for item in adapter.search(
                query,
                max_price=max_price,
                min_price=min_price,
                condition=condition,
                max_results=per_site,
            ):
                await self._cooldown.wait_if_needed()
                yield validate_item(item)
                self._cooldown.record_listing()
                count += 1
                if count >= per_site:
                    break

    async def watch(
        self,
        query: str,
        *,
        on_new: Callable[[Item], Awaitable[None]] | None = None,
        interval_s: int = 600,
        max_runtime_s: int | None = None,
        **search_kwargs: Any,
    ) -> AsyncIterator[Item]:
        seen: set[tuple[SiteName, str]] = set()
        start = time.monotonic()
        while True:
            if max_runtime_s is not None and time.monotonic() - start >= max_runtime_s:
                break
            async for item in self.search(query, **search_kwargs):
                key = (item.site, item.item_id)
                if key not in seen:
                    seen.add(key)
                    if on_new is not None:
                        await on_new(item)
                    yield item
            await asyncio.sleep(interval_s)

    async def watch_seller(
        self,
        site: SiteName,
        seller_id: str,
        *,
        on_new: Callable[[Item], Awaitable[None]] | None = None,
        interval_s: int = 600,
        max_runtime_s: int | None = None,
    ) -> AsyncIterator[Item]:
        seen: set[str] = set()
        start = time.monotonic()
        adapter = self._adapters[site]
        while True:
            if max_runtime_s is not None and time.monotonic() - start >= max_runtime_s:
                break
            async for item in adapter.fetch_seller(seller_id):
                if item.item_id not in seen:
                    seen.add(item.item_id)
                    if on_new is not None:
                        await on_new(item)
                    yield item
                    self._cooldown.record_listing()
            await asyncio.sleep(interval_s)