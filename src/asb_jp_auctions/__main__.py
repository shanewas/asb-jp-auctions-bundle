"""CLI: asb-jp-auctions search ..."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from asb_jp_auctions._version import __version__
from asb_jp_auctions.item import Item, SiteName
from asb_jp_auctions.watcher import Watcher


def _item_to_dict(item: Item) -> dict[str, object]:
    from dataclasses import asdict
    from datetime import datetime
    from enum import Enum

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


async def _cmd_search(args: argparse.Namespace) -> int:
    sites: list[SiteName] | None = None
    if args.site:
        sites = [SiteName(args.site)]
    async with Watcher(proxy=args.proxy, warm_up=not args.no_warm_up) as w:
        async for item in w.search(
            args.query,
            max_price=args.max_price,
            min_price=args.min_price,
            sites=sites,
            max_results=args.max_results,
        ):
            print(json.dumps(_item_to_dict(item), ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="asb-jp-auctions")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    search_p = sub.add_parser("search", help="Search listings (JSON lines)")
    search_p.add_argument("query", help="Search query (Japanese OK)")
    search_p.add_argument("--max-price", type=int, default=None)
    search_p.add_argument("--min-price", type=int, default=None)
    search_p.add_argument("--site", choices=["yahoo", "mercari"], default=None)
    search_p.add_argument("--max-results", type=int, default=100)
    search_p.add_argument("--proxy", default=None)
    search_p.add_argument("--no-warm-up", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "search":
        return asyncio.run(_cmd_search(args))
    if args.command is None and "--version" in (argv or sys.argv[1:]):
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())