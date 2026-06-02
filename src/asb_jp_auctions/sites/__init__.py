"""Site adapters for supported Japanese marketplaces."""

from typing import cast

from asb_jp_auctions.item import SiteName
from asb_jp_auctions.sites.base import SiteAdapter
from asb_jp_auctions.sites.mercari import MercariAdapter
from asb_jp_auctions.sites.yahoo import YahooAdapter

__all__ = [
    "SiteAdapter",
    "SiteName",
    "YahooAdapter",
    "MercariAdapter",
    "get_adapter",
]


def get_adapter(
    site: SiteName,
    *,
    http_client: object,
    browser: object | None = None,
) -> SiteAdapter:
    if site == SiteName.YAHOO:
        from asb_jp_auctions.http_client import JpHttpClient

        assert isinstance(http_client, JpHttpClient)
        return cast(SiteAdapter, YahooAdapter(http_client))
    if site == SiteName.MERCARI:
        from asb_jp_auctions.http_client import JpHttpClient

        assert isinstance(http_client, JpHttpClient)
        return cast(SiteAdapter, MercariAdapter(http_client, browser=browser))
    msg = f"unsupported site: {site}"
    raise ValueError(msg)