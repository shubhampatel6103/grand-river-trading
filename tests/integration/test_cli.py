import os
import subprocess
import sys
from pathlib import Path

CONFIG = Path(__file__).parents[2] / "configs" / "base.yaml"


def run(tmp_path, *args):
    """Run from an unrelated folder so only the installed package can be imported."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["TRADER_TEST_SECRET"] = "do-not-print"
    return subprocess.run(
        [sys.executable, "-m", "trader", *args],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60,
    )


def test_help(tmp_path):
    result = run(tmp_path, "--help")
    assert result.returncode == 0
    assert "validate-config" in result.stdout


def test_info(tmp_path):
    result = run(tmp_path, "info", "--config", str(CONFIG))
    assert result.returncode == 0, result.stderr
    assert "America/New_York" in result.stdout
    assert "do-not-print" not in result.stdout + result.stderr


def test_validate_good_config(tmp_path):
    assert run(tmp_path, "validate-config", "--config", str(CONFIG)).returncode == 0


def test_validate_bad_config(tmp_path):
    result = run(tmp_path, "validate-config", "--config", str(tmp_path / "missing.yaml"))
    assert result.returncode == 1
    assert "cannot read" in result.stderr
