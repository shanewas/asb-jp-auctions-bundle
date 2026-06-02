"""Per-site rate limiting and JP time-of-day pacing."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")


@dataclass
class SiteRateLimit:
    min_interval_s: float
    searches_before_cooldown: int
    cooldown_s: int
    _search_count: int = 0
    _last_search: datetime | None = None
    _cooldown_until: datetime | None = None
    _now_fn: Callable[[], datetime] = field(default=datetime.now, repr=False)

    def _now(self) -> datetime:
        return self._now_fn()

    def _in_cooldown(self) -> bool:
        if self._cooldown_until is None:
            return False
        return self._now() < self._cooldown_until

    async def acquire(self) -> None:
        now = self._now()
        if self._in_cooldown():
            wait = (self._cooldown_until - now).total_seconds()  # type: ignore[operator]
            await asyncio.sleep(max(0.0, wait))

        pacing = _jp_pacing_interval_s(now)
        if self._last_search is not None:
            elapsed = (now - self._last_search).total_seconds()
            wait = max(self.min_interval_s, pacing) - elapsed
            if wait > 0:
                await asyncio.sleep(wait)

        self._last_search = self._now()
        self._search_count += 1
        if self._search_count >= self.searches_before_cooldown:
            self._cooldown_until = self._now() + timedelta(seconds=self.cooldown_s)
            self._search_count = 0


def _jp_pacing_interval_s(now: datetime) -> float:
    """8–10 searches/min work hours; 4–6/min night (JST). Returns min seconds between searches."""
    jst = now.astimezone(JST) if now.tzinfo else now.replace(tzinfo=timezone.utc).astimezone(JST)
    hour = jst.hour
    if 9 <= hour < 18:
        return 60.0 / 9.0  # ~9/min midpoint
    return 60.0 / 5.0  # ~5/min night


YAHOO_RATE = SiteRateLimit(min_interval_s=5.0, searches_before_cooldown=30, cooldown_s=3600)
MERCARI_RATE = SiteRateLimit(min_interval_s=10.0, searches_before_cooldown=20, cooldown_s=3600)