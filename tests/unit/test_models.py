from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from pydantic import ValidationError

from trader.core.enums import Timeframe
from trader.core.models import Bar, normalize_symbol

NY = ZoneInfo("America/New_York")
START = datetime(2026, 3, 9, 15, 30, tzinfo=NY)
END = START + timedelta(minutes=30)


def make_bar(**changes):
    fields = dict(
        symbol="spy", timeframe=Timeframe.H1, timestamp_start_utc=START,
        timestamp_end_utc=END, available_at_utc=END,
        open=100.0, high=101.0, low=99.0, close=100.5, volume=10,
    )
    return Bar(**(fields | changes))


def test_valid_short_bar_is_normalized_to_utc():
    bar = make_bar()
    assert bar.symbol == "SPY"
    assert bar.timestamp_start_utc.utcoffset() == timedelta(0)
    assert bar.timestamp_start_utc.hour == 19  # daylight time


@pytest.mark.parametrize("raw, expected", [(" brk.b ", "BRK.B"), ("F", "F")])
def test_symbol_accepted(raw, expected):
    assert normalize_symbol(raw) == expected


@pytest.mark.parametrize("raw", ["", "  ", "BRK-B", "AB1", "TOOLONG", "ß"])
def test_symbol_rejected(raw):
    with pytest.raises(ValueError):
        normalize_symbol(raw)


@pytest.mark.parametrize(
    "changes",
    [
        {"timeframe": "5m"},
        {"high": 100.0},
        {"low": 100.2},
        {"volume": -1},
        {"close": float("nan")},
        {"high": float("inf")},
        {"open": 0},
        {"timestamp_start_utc": datetime(2026, 3, 9, 15, 30)},  # noqa: DTZ001
        {"timestamp_end_utc": START},
        {"timestamp_end_utc": START + timedelta(minutes=61)},
        {"available_at_utc": END - timedelta(seconds=1)},
        {"timeframe": Timeframe.D1, "timestamp_end_utc": START + timedelta(days=1),
         "available_at_utc": START + timedelta(days=1)},
        {"provider_field": 1},
    ],
)
def test_invalid_bar_rejected(changes):
    with pytest.raises(ValidationError):
        make_bar(**changes)
