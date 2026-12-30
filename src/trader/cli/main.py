import argparse
import logging
import platform
from importlib.metadata import version
from pathlib import Path

from trader.core.config import Config, load_config
from trader.core.exceptions import ConfigurationError
from trader.monitoring.logging import setup_logging

DEFAULT_CONFIG = Path("configs") / "base.yaml"
log = logging.getLogger("trader.cli")


def _build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="path to base.yaml (default: %(default)s)",
    )
    parser = argparse.ArgumentParser(prog="trader", description="Trading platform CLI")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("info", parents=[common], help="show application settings")
    commands.add_parser("validate-config", parents=[common], help="check the config files")
    return parser


def _print_info(config: Config, path: Path) -> None:
    rows = {
        "Application": f"{config.app.name} {version('trader')}",
        "Python": platform.python_version(),
        "Environment": config.app.environment,
        "Config": path.resolve(),
        "Timeframes": ", ".join(config.market.supported_timeframes),
        "Storage timezone": config.market.storage_timezone,
        "Exchange timezone": config.market.timezone,
    }
    for label, value in rows.items():
        print(f"{label:<18} {value}")


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    setup_logging()
    try:
        config = load_config(args.config)
        setup_logging(config.app.log_level)
        if args.command == "info":
            _print_info(config, args.config)
        else:
            print(f"Configuration OK: {args.config}")
    except ConfigurationError as exc:
        log.error("%s", exc)
        return 1
    except Exception:
        log.exception("unexpected failure")
        return 1
    return 0
