"""Telegram notifier."""

from __future__ import annotations

import logging

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item

logger = logging.getLogger(__name__)

_API = "https://api.telegram.org/bot{token}/sendMessage"


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str) -> None:
        self._token = bot_token
        self._chat_id = chat_id

    def _format(self, item: Item) -> str:
        return (
            f"*{item.site.value}* — {item.title}\n"
            f"¥{item.price_jpy:,}\n"
            f"{item.url}"
        )

    async def send(self, item: Item) -> None:
        url = _API.format(token=self._token)
        payload = {
            "chat_id": self._chat_id,
            "text": self._format(item),
            "parse_mode": "Markdown",
            "disable_web_page_preview": False,
        }
        async with JpHttpClient() as client:
            resp = await client.post_json(url, payload)
            if resp.status_code >= 400:
                logger.warning("telegram send failed status=%s", resp.status_code)
            else:
                logger.debug("telegram sent item_id=%s", item.item_id)