"""One-shot search example."""

import asyncio

from asb_jp_auctions import Watcher


async def main() -> None:
    async with Watcher(warm_up=False) as w:
        async for item in w.search("セイコー 5スポーツ", max_price=20000):
            print(item.site.value, item.title, item.price_jpy, item.url)


if __name__ == "__main__":
    asyncio.run(main())