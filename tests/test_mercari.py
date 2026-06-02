"""Mercari adapter and contract tests."""

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
import respx
from httpx import Response

from asb_jp_auctions.http_client import JpHttpClient
from asb_jp_auctions.item import SiteName
from asb_jp_auctions.sites.mercari import MercariAdapter

FIXTURE_NOW = datetime(2024, 6, 15, 12, 0, 0)
FIXTURE_HTML = (Path(__file__).parent / "fixtures" / "mercari_search.html").read_text(
    encoding="utf-8"
)


def test_mercari_contract_selectors_in_fixture() -> None:
    """Fail loudly if key Mercari markers disappear from fixture."""
    required = ("__NEXT_DATA__", "item-cell")
    missing = [m for m in required if m not in FIXTURE_HTML]
    assert not missing, f"Mercari fixture missing selectors: {missing}"


@respx.mock
@pytest.mark.asyncio
async def test_mercari_search_http_fallback() -> None:
    respx.get(url__regex=r".*jp\.mercari\.com/search.*").mock(
        return_value=Response(200, text=FIXTURE_HTML)
    )
    async with JpHttpClient() as http:
        adapter = MercariAdapter(http)
        adapter._use_browser = False
        with patch("asb_jp_auctions.sites.mercari.datetime") as dt:
            dt.now.return_value = FIXTURE_NOW
            items = [i async for i in adapter.search("セイコー", max_results=5)]
    assert len(items) >= 2
    assert items[0].site == SiteName.MERCARI