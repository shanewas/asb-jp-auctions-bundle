"""Notifier tests."""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
import respx
from httpx import Response

from asb_jp_auctions.item import Item, ItemCondition, SiteName
from asb_jp_auctions.notify.discord import DiscordNotifier
from asb_jp_auctions.notify.telegram import TelegramNotifier
from asb_jp_auctions.notify.webhook import WebhookNotifier

FIXTURE_NOW = datetime(2024, 6, 15, 12, 0, 0)


def _sample_item() -> Item:
    return Item(
        site=SiteName.YAHOO,
        item_id="k1",
        title="テスト商品",
        title_romaji=None,
        price_jpy=5000,
        shipping_jpy=None,
        condition=ItemCondition.USED,
        seller_id=None,
        seller_name=None,
        seller_rating=None,
        url="https://example.com/item",
        thumbnail_url="https://example.com/t.jpg",
        bids=None,
        ends_at=None,
        posted_at=None,
        scraped_at=FIXTURE_NOW,
        raw=None,
    )


@respx.mock
@pytest.mark.asyncio
async def test_telegram_send() -> None:
    respx.post(url__regex=r".*api\.telegram\.org.*").mock(
        return_value=Response(200, json={"ok": True})
    )
    n = TelegramNotifier("token", "chat")
    await n.send(_sample_item())


@respx.mock
@pytest.mark.asyncio
async def test_discord_send() -> None:
    respx.post("https://discord.test/hook").mock(return_value=Response(204))
    n = DiscordNotifier("https://discord.test/hook")
    await n.send(_sample_item())


@respx.mock
@pytest.mark.asyncio
async def test_webhook_send() -> None:
    respx.post("https://hooks.example/listing").mock(return_value=Response(200))
    n = WebhookNotifier("https://hooks.example/listing")
    await n.send(_sample_item())


@pytest.mark.asyncio
async def test_warm_up_mock() -> None:
    from asb_jp_auctions.persona.warmup import run_warm_up
    from asb_jp_auctions.sites.yahoo import YahooAdapter

    adapter = AsyncMock(spec=YahooAdapter)
    adapter.base_url = "https://auctions.yahoo.co.jp"
    adapter.warm_up = AsyncMock()
    adapter._http = AsyncMock()
    adapter._http.fetch_text = AsyncMock(return_value=(200, ""))
    with patch("asb_jp_auctions.persona.warmup.asyncio.sleep", new_callable=AsyncMock):
        await run_warm_up([adapter], duration_s=1)
    adapter.warm_up.assert_awaited()