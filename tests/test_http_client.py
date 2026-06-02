"""HTTP client tests."""

import pytest

from asb_jp_auctions.http_client import jp_document_headers


def test_jp_headers_chrome_130() -> None:
    h = jp_document_headers()
    assert "ja-JP" in h["Accept-Language"]
    assert "Chrome/131" in h["User-Agent"]


def test_jp_headers_referer() -> None:
    h = jp_document_headers(referer="https://auctions.yahoo.co.jp/")
    assert h["Referer"] == "https://auctions.yahoo.co.jp/"
    assert h["sec-fetch-site"] == "same-origin"


@pytest.mark.asyncio
async def test_jp_http_client_context() -> None:
    from asb_jp_auctions.http_client import JpHttpClient

    async with JpHttpClient() as client:
        assert client._client is not None
    assert client._client is None