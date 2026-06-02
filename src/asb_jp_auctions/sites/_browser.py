"""Optional browser fetch via agentic-stealth-browser."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def browser_available() -> bool:
    try:
        import agentic_stealth_browser  # noqa: F401

        return True
    except ImportError:
        return False


async def fetch_html(url: str, *, proxy: str | None = None) -> str:
    """Fetch rendered HTML using AgentBrowser (requires [browser] extra)."""
    try:
        from agentic_stealth_browser import AgentBrowser
    except ImportError as exc:
        msg = 'Mercari browser mode requires: pip install "asb-jp-auctions-bundle[browser]"'
        raise ImportError(msg) from exc

    async with AgentBrowser(proxy=proxy) as browser:
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")
        html: str = await page.content()
        logger.debug("browser fetch url=%s len=%d", url, len(html))
        return html