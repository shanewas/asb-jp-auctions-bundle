"""Rate limit pacing tests."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from asb_jp_auctions.rate_limit import _jp_pacing_interval_s

JST = ZoneInfo("Asia/Tokyo")


def test_work_hours_faster_pacing() -> None:
    work = datetime(2024, 6, 3, 10, 0, tzinfo=JST)
    night = datetime(2024, 6, 3, 22, 0, tzinfo=JST)
    assert _jp_pacing_interval_s(work) < _jp_pacing_interval_s(night)


def test_utc_converts_to_jst() -> None:
    utc_noon = datetime(2024, 6, 3, 3, 0, tzinfo=timezone.utc)  # 12:00 JST
    assert _jp_pacing_interval_s(utc_noon) < 10.0