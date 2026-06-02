"""Generic JSON webhook notifier."""

from __future__ import annotations

import logging
from dataclasses import asdict
from datetime import datetime
from enum import Enum

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import Item

logger = logging.getLogger(__name__)


def _serialize(item: Item) -> dict[str, object]:
    d = asdict(item)
    out: dict[str, object] = {}
    for k, v in d.items():
        if isinstance(v, Enum):
            out[k] = v.value
        elif isinstance(v, datetime):
            out[k] = v.isoformat()
        else:
            out[k] = v
    return out


class WebhookNotifier:
    def __init__(self, url: str) -> None:
        self._url = url

    async def send(self, item: Item) -> None:
        async with JpHttpClient() as client:
            resp = await client.post_json(self._url, _serialize(item))
            if resp.status_code >= 400:
                logger.warning("webhook send failed status=%s", resp.status_code)