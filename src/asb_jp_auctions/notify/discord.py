"""Discord webhook notifier."""

from __future__ import annotations

import logging

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item

logger = logging.getLogger(__name__)


class DiscordNotifier:
    def __init__(self, webhook_url: str) -> None:
        self._url = webhook_url

    def _embed(self, item: Item) -> dict[str, object]:
        return {
            "embeds": [
                {
                    "title": item.title[:256],
                    "url": item.url,
                    "description": f"¥{item.price_jpy:,} — {item.site.value}",
                    "thumbnail": {"url": item.thumbnail_url} if item.thumbnail_url else {},
                }
            ]
        }

    async def send(self, item: Item) -> None:
        async with JpHttpClient() as client:
            resp = await client.post_json(self._url, self._embed(item))
            if resp.status_code >= 400:
                logger.warning("discord send failed status=%s", resp.status_code)