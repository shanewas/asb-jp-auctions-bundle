"""Watch query and notify via Telegram (set env or edit tokens)."""

import asyncio
import os

from asb_jp_auctions import Watcher
from asb_jp_auctions.notify import TelegramNotifier


async def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    notifier = TelegramNotifier(token, chat) if token and chat else None

    async with Watcher(warm_up=False) as w:
        async for item in w.watch("セイコー 5スポーツ", max_price=20000, interval_s=600):
            if notifier:
                await notifier.send(item)
            print("new:", item.title, item.price_jpy)


if __name__ == "__main__":
    asyncio.run(main())