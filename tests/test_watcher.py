"""Watcher integration (mocked)."""

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
import respx
from httpx import Response

from asb_jp_auctions.item import SiteName
from asb_jp_auctions.watcher import Watcher

FIXTURE_NOW = datetime(2024, 6, 15, 12, 0, 0)
_fixtures = Path(__file__).parent / "fixtures"
YAHOO_HTML = (_fixtures / "yahoo_search.html").read_text(encoding="utf-8")
MERCARI_HTML = (_fixtures / "mercari_search.html").read_text(encoding="utf-8")


@respx.mock
@pytest.mark.asyncio
async def test_watcher_search_yahoo_only() -> None:
    respx.get(url__regex=r".*yahoo\.co\.jp.*").mock(return_value=Response(200, text=YAHOO_HTML))
    respx.get(url__regex=r".*mercari\.com.*").mock(return_value=Response(200, text=MERCARI_HTML))
    with (
        patch("asb_jp_auctions.persona.warmup.run_warm_up", return_value=None),
        patch("asb_jp_auctions.sites.yahoo.datetime") as ydt,
        patch("asb_jp_auctions.sites.mercari.datetime") as mdt,
    ):
        ydt.now.return_value = FIXTURE_NOW
        mdt.now.return_value = FIXTURE_NOW
        async with Watcher(warm_up=False) as w:
            items = [
                i
                async for i in w.search("セイコー", sites=[SiteName.YAHOO], max_results=5)
            ]
    assert len(items) >= 1
    assert items[0].site == SiteName.YAHOO


@pytest.mark.asyncio
async def test_watcher_context_closes() -> None:
    with patch("asb_jp_auctions.persona.warmup.run_warm_up", return_value=None):
        async with Watcher(warm_up=False) as w:
            assert w._http is not None
        assert w._http is None