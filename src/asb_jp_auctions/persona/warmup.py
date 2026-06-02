"""Persona warm-up routine before first search."""

from __future__ import annotations

import asyncio
import logging
import random

from asb_jp_auctions.sites.base import SiteAdapter

logger = logging.getLogger(__name__)


async def run_warm_up(
    adapters: list[SiteAdapter],
    *,
    duration_s: int = 300,
) -> None:
    """Visit front pages, browse categories, idle."""
    for adapter in adapters:
        await adapter.warm_up()
        cats = [
            f"{adapter.base_url}/",
            f"{adapter.base_url}/category/",
        ]
        for url in random.sample(cats, k=min(2, len(cats))):
            http = getattr(adapter, "_http", None)
            if http is not None:
                await http.fetch_text(url)
    idle = min(duration_s, 300)
    logger.info("warm_up idle %ds", idle)
    await asyncio.sleep(idle)