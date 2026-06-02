"""Watch a specific seller."""

import asyncio

from asb_jp_auctions import Watcher
from asb_jp_auctions.item import SiteName


async def main() -> None:
    async with Watcher(warm_up=False) as w:
        async for item in w.watch_seller(SiteName.YAHOO, "seller_example_id"):
            print(item.title, item.url)


if __name__ == "__main__":
    asyncio.run(main())