"""Site adapter protocol."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

from asb_jp_auctions.item import Item, ItemCondition, SiteName


@runtime_checkable
class SiteAdapter(Protocol):
    name: SiteName
    base_url: str
    requires_browser: bool

    def search(
        self,
        query: str,
        *,
        max_price: int | None = None,
        min_price: int | None = None,
        condition: ItemCondition | None = None,
        max_results: int = 100,
    ) -> AsyncIterator[Item]: ...

    def fetch_seller(
        self,
        seller_id: str,
        *,
        max_results: int = 100,
    ) -> AsyncIterator[Item]: ...

    async def warm_up(self) -> None: ...