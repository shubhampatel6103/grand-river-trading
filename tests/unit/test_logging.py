import logging

from trader.monitoring.logging import setup_logging


def test_setup_is_idempotent_and_respects_level(capsys):
    setup_logging("WARNING")
    setup_logging("WARNING")
    log = logging.getLogger("trader.test")
    log.info("hidden")
    log.warning("shown")
    err = capsys.readouterr().err
    assert err.count("shown") == 1
    assert "hidden" not in err


def test_traceback_is_logged(capsys):
    setup_logging()
    try:
        raise RuntimeError("boom")
    except RuntimeError:
        logging.getLogger("trader.test").exception("failed")
    assert "Traceback" in capsys.readouterr().err
