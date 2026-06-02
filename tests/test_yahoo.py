"""Yahoo adapter tests (mocked HTTP)."""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
import respx
from httpx import Response

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import SiteName
from asb_jp_auctions.sites.yahoo import YahooAdapter

FIXTURE_NOW = datetime(2024, 6, 15, 12, 0, 0)


@pytest.fixture
def yahoo_html() -> str:
    from pathlib import Path

    return (Path(__file__).parent / "fixtures" / "yahoo_search.html").read_text(encoding="utf-8")


@respx.mock
@pytest.mark.asyncio
async def test_yahoo_search_mock(yahoo_html: str) -> None:
    respx.get(url__regex=r".*auctions\.yahoo\.co\.jp/search.*").mock(
        return_value=Response(200, text=yahoo_html)
    )
    async with JpHttpClient() as http:
        adapter = YahooAdapter(http)
        with patch("asb_jp_auctions.sites.yahoo.datetime") as dt:
            dt.now.return_value = FIXTURE_NOW
            dt.side_effect = lambda *a, **k: datetime.now(*a, **k)
            items = [i async for i in adapter.search("セイコー", max_results=10)]
    assert len(items) >= 1
    assert items[0].site == SiteName.YAHOO


@pytest.mark.asyncio
async def test_yahoo_warm_up() -> None:
    async with JpHttpClient() as http:
        adapter = YahooAdapter(http)
        http.fetch_text = AsyncMock(return_value=(200, "<html></html>"))  # type: ignore[method-assign]
        await adapter.warm_up()
        assert http.fetch_text.await_count >= 1