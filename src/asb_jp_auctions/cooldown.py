"""Anti-block cooldown state machine."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class CooldownRules:
    after_n_listings: int = 100
    after_n_listings_s: int = 4 * 3600
    on_429_s: int = 3600
    on_503_s: int = 3600
    on_captcha_s: int = 24 * 3600


@dataclass
class CooldownManager:
    rules: CooldownRules = field(default_factory=CooldownRules)
    listings_fetched: int = 0
    _blocked_until: datetime | None = field(default=None, repr=False)
    _now_fn: Callable[[], datetime] = field(default=datetime.now, repr=False)

    def is_active(self) -> bool:
        if self._blocked_until is None:
            return False
        return self._now_fn() < self._blocked_until

    def seconds_remaining(self) -> float:
        if self._blocked_until is None:
            return 0.0
        delta = self._blocked_until - self._now_fn()
        return max(0.0, delta.total_seconds())

    def _block_for(self, seconds: int, reason: str) -> None:
        until = self._now_fn() + timedelta(seconds=seconds)
        if self._blocked_until is None or until > self._blocked_until:
            self._blocked_until = until
        self._reason = reason

    async def wait_if_needed(self) -> None:
        remaining = self.seconds_remaining()
        if remaining > 0:
            await asyncio.sleep(remaining)

    def record_listing(self) -> None:
        self.listings_fetched += 1
        if self.listings_fetched >= self.rules.after_n_listings:
            self._block_for(self.rules.after_n_listings_s, "listing_limit")
            self.listings_fetched = 0

    def on_http_error(self, status: int) -> None:
        if status == 429:
            self._block_for(self.rules.on_429_s, "http_429")
        elif status == 503:
            self._block_for(self.rules.on_503_s, "http_503")

    def on_captcha(self) -> None:
        self._block_for(self.rules.on_captcha_s, "captcha")

    @property
    def reason(self) -> str | None:
        return getattr(self, "_reason", None)