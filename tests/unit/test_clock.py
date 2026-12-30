from datetime import UTC, datetime, timedelta

import pytest

from trader.core.clock import FakeClock, SystemClock


def test_system_clock_is_utc():
    assert SystemClock().now().utcoffset() == timedelta(0)


def test_fake_clock_advances_only_forward():
    clock = FakeClock(datetime(2026, 1, 2, tzinfo=UTC))
    clock.advance(timedelta(hours=1))
    assert clock.now() == datetime(2026, 1, 2, 1, tzinfo=UTC)
    with pytest.raises(ValueError):
        clock.advance(timedelta(seconds=-1))


def test_fake_clock_rejects_naive_start():
    with pytest.raises(ValueError):
        FakeClock(datetime(2026, 1, 2))  # noqa: DTZ001
