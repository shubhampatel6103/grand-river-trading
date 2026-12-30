"""Load and validate the YAML configuration set."""

from pathlib import Path
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

import yaml
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError

from trader.core.enums import Environment, SessionPolicy, Timeframe
from trader.core.exceptions import ConfigurationError

SIBLINGS = ("data.yaml", "portfolio.yaml", "backtest.yaml")


def _check_timezone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (KeyError, ValueError, OSError) as exc:
        raise ValueError(f"unknown timezone: {value!r}") from exc
    return value


def _check_relative(value: Path) -> Path:
    if value.anchor:
        raise ValueError("path must be relative")
    return value


def _check_unique(value: tuple[Timeframe, ...]) -> tuple[Timeframe, ...]:
    if len(set(value)) != len(value):
        raise ValueError("duplicate timeframe")
    return value


RelativePath = Annotated[Path, AfterValidator(_check_relative)]


class _Section(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class AppConfig(_Section):
    name: Annotated[str, Field(min_length=1)]
    environment: Environment
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class PathsConfig(_Section):
    data_dir: RelativePath
    log_dir: RelativePath


class MarketConfig(_Section):
    region: Literal["US"]
    timezone: Annotated[str, AfterValidator(_check_timezone)]
    storage_timezone: Literal["UTC"]
    supported_timeframes: Annotated[
        tuple[Timeframe, ...], Field(min_length=1), AfterValidator(_check_unique)
    ]
    session_policy: SessionPolicy


class PortfolioConfig(_Section):
    base_currency: Literal["USD"]


class BacktestConfig(_Section):
    fill_convention: Literal["next_bar_open"]


class Config(_Section):
    app: AppConfig
    paths: PathsConfig
    market: MarketConfig
    portfolio: PortfolioConfig
    backtest: BacktestConfig


class _UniqueKeyLoader(yaml.SafeLoader):
    """PyYAML silently keeps the last duplicate key; reject it instead."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=True)
            if key in seen:
                raise ConfigurationError(f"duplicate key {key!r} {key_node.start_mark}")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _read(path: Path) -> dict:
    try:
        content = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)
    except (OSError, UnicodeError, yaml.YAMLError, TypeError) as exc:
        raise ConfigurationError(f"cannot read {path}: {exc}") from exc
    if not isinstance(content, dict):
        raise ConfigurationError(f"{path} must contain key: value settings")
    return content


def load_config(base_path: Path | str) -> Config:
    base_path = Path(base_path)
    merged: dict = {}
    for path in (base_path, *(base_path.parent / name for name in SIBLINGS)):
        content = _read(path)
        duplicated = merged.keys() & content.keys()
        if duplicated:
            names = sorted(map(str, duplicated))
            raise ConfigurationError(f"{path} repeats top-level keys: {names}")
        merged.update(content)
    try:
        return Config.model_validate(merged)
    except ValidationError as exc:
        raise ConfigurationError(f"invalid configuration:\n{exc}") from exc
