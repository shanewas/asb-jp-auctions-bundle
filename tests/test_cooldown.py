"""Cooldown manager tests."""

from datetime import datetime, timedelta

import pytest

from asb_jp_auctions.cooldown import CooldownManager, CooldownRules


class FixedClock:
    def __init__(self) -> None:
        self.t = datetime(2024, 1, 1, 12, 0, 0)

    def __call__(self) -> datetime:
        return self.t

    def advance(self, seconds: int) -> None:
        self.t += timedelta(seconds=seconds)


@pytest.mark.asyncio
async def test_cooldown_on_429() -> None:
    clock = FixedClock()
    mgr = CooldownManager(rules=CooldownRules(on_429_s=60))
    mgr._now_fn = clock
    mgr.on_http_error(429)
    assert mgr.is_active()
    assert mgr.seconds_remaining() == 60.0
    clock.advance(61)
    assert not mgr.is_active()


def test_listing_limit_triggers_cooldown() -> None:
    clock = FixedClock()
    rules = CooldownRules(after_n_listings=3, after_n_listings_s=100)
    mgr = CooldownManager(rules=rules)
    mgr._now_fn = clock
    for _ in range(3):
        mgr.record_listing()
    assert mgr.is_active()