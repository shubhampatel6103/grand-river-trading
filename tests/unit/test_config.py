import shutil
from pathlib import Path

import pytest

from trader.core.config import load_config
from trader.core.exceptions import ConfigurationError

REPO_CONFIGS = Path(__file__).parents[2] / "configs"


@pytest.fixture
def configs(tmp_path):
    return Path(shutil.copytree(REPO_CONFIGS, tmp_path / "configs"))


def test_committed_config_loads(configs):
    config = load_config(configs / "base.yaml")
    assert config.market.supported_timeframes == ("1h", "1d")


@pytest.mark.parametrize(
    "file, old, new",
    [
        ("base.yaml", "  name: trader\n", ""),
        ("base.yaml", "INFO", "LOUD"),
        ("base.yaml", "data_dir: data", "data_dir: /tmp/data"),
        ("base.yaml", "  name: trader\n", "  name: trader\n  name: other\n"),
        ("base.yaml", "app:", "market: {}\napp:"),
        ("data.yaml", "America/New_York", "Mars/Olympus"),
        ("data.yaml", "[1h, 1d]", "[5m]"),
        ("data.yaml", "[1h, 1d]", "[1d, 1d]"),
        ("portfolio.yaml", "base_currency", "base_curency"),
    ],
)
def test_bad_config_rejected(configs, file, old, new):
    path = configs / file
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_config(configs / "base.yaml")


def test_missing_file_rejected(configs):
    (configs / "data.yaml").unlink()
    with pytest.raises(ConfigurationError):
        load_config(configs / "base.yaml")
