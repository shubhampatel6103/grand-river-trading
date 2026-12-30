import re
from datetime import datetime, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from trader.core.clock import ensure_utc
from trader.core.enums import Timeframe

EXCHANGE_TZ = ZoneInfo("America/New_York")

# Canonical form: letters, with an optional dot class suffix (BRK.B).
_SYMBOL = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")


def normalize_symbol(value: str) -> str:
    text = value.strip()
    if not text.isascii() or not _SYMBOL.fullmatch(text.upper()):
        raise ValueError(f"malformed symbol: {value!r}")
    return text.upper()


Symbol = Annotated[str, AfterValidator(normalize_symbol)]
UtcDatetime = Annotated[datetime, Field(strict=True), AfterValidator(ensure_utc)]
Price = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class Bar(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    symbol: Symbol
    timeframe: Timeframe
    timestamp_start_utc: UtcDatetime
    timestamp_end_utc: UtcDatetime
    available_at_utc: UtcDatetime
    open: Price
    high: Price
    low: Price
    close: Price
    volume: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def check_invariants(self) -> "Bar":
        start, end = self.timestamp_start_utc, self.timestamp_end_utc
        if end <= start:
            raise ValueError("bar end must be after bar start")
        if self.available_at_utc < end:
            raise ValueError("available_at_utc cannot be before bar end")
        if self.timeframe is Timeframe.H1 and end - start > timedelta(hours=1):
            raise ValueError("1h bar is longer than one hour")
        if self.timeframe is Timeframe.D1:
            same_day = start.astimezone(EXCHANGE_TZ).date() == end.astimezone(EXCHANGE_TZ).date()
            if not same_day:
                raise ValueError("1d bar must start and end on the same exchange date")
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("high is below open, close or low")
        if self.low > min(self.open, self.close):
            raise ValueError("low is above open or close")
        return self
