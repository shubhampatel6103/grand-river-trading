from enum import StrEnum


class Timeframe(StrEnum):
    H1 = "1h"
    D1 = "1d"


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PAPER = "paper"
    PRODUCTION = "production"


class SessionPolicy(StrEnum):
    REGULAR_HOURS = "regular_hours"
    EXTENDED_HOURS = "extended_hours"
