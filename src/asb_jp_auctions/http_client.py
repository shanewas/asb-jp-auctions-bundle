"""Async HTTP client with inlined chrome-130-jp header profile."""

from __future__ import annotations

import logging
from typing import Any, Final
from urllib.parse import urlparse

import httpx

logger = logging.getLogger(__name__)

# Inlined from web-impersonator chrome-130-jp document profile (v0.2: use web-impersonator).
_CHROME_130_JP_DOCUMENT: Final[dict[str, str]] = {
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,"
        "image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7"
    ),
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "ja-JP,ja;q=0.9,en-US;q=0.8,en;q=0.7",
    "Priority": "u=0, i",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "none",
    "sec-fetch-user": "?1",
}


def jp_document_headers(
    *,
    referer: str | None = None,
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    """Build JP Chrome document headers; optional Referer and extras."""
    headers = dict(_CHROME_130_JP_DOCUMENT)
    if referer:
        headers["Referer"] = referer
        headers["sec-fetch-site"] = "same-origin"
    if extra:
        headers.update(extra)
    return headers


class JpHttpClient:
    """httpx.AsyncClient wrapper with JP defaults and proxy support."""

    def __init__(
        self,
        *,
        proxy: str | None = None,
        timeout_s: float = 30.0,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self._proxy = proxy
        self._timeout = timeout_s
        self._extra_headers = extra_headers or {}
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> JpHttpClient:
        self._client = httpx.AsyncClient(
            proxy=self._proxy,
            timeout=httpx.Timeout(self._timeout),
            follow_redirects=True,
            headers=jp_document_headers(extra=self._extra_headers),
        )
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _ensure_client(self) -> httpx.AsyncClient:
        if self._client is None:
            msg = "JpHttpClient not started; use async with"
            raise RuntimeError(msg)
        return self._client

    async def get(
        self,
        url: str,
        *,
        referer: str | None = None,
        params: dict[str, str | int] | None = None,
    ) -> httpx.Response:
        client = self._ensure_client()
        headers = jp_document_headers(referer=referer, extra=self._extra_headers)
        host = urlparse(url).netloc
        logger.debug("GET %s host=%s", url, host)
        response = await client.get(url, headers=headers, params=params)
        logger.debug("GET %s status=%s", url, response.status_code)
        return response

    async def fetch_text(
        self,
        url: str,
        *,
        referer: str | None = None,
        params: dict[str, str | int] | None = None,
    ) -> tuple[int, str]:
        """Fetch URL; return (status_code, utf-8 text)."""
        response = await self.get(url, referer=referer, params=params)
        response.encoding = "utf-8"
        return response.status_code, response.text

    async def post_json(
        self,
        url: str,
        payload: dict[str, Any],
        *,
        extra_headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        client = self._ensure_client()
        headers = {"Content-Type": "application/json"}
        if extra_headers:
            headers.update(extra_headers)
        return await client.post(url, json=payload, headers=headers)