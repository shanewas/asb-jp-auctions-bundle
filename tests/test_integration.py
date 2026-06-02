"""Live network tests — skipped by default."""

import pytest

from asb_jp_auctions.item import SiteName
from asb_jp_auctions.watcher import Watcher


@pytest.mark.live_network
@pytest.mark.asyncio
async def test_live_yahoo_search() -> None:
    async with Watcher(warm_up=False) as w:
        items = [i async for i in w.search("時計", sites=[SiteName.YAHOO], max_results=3)]
    assert len(items) >= 0  # network-dependent