"""Notifier protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from asb_jp_auctions.item import Item


@runtime_checkable
class Notifier(Protocol):
    async def send(self, item: Item) -> None: ...