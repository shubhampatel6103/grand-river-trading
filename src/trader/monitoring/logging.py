import logging
import sys
import time

FORMAT = "%(asctime)sZ %(levelname)s %(name)s: %(message)s"


class _TraderHandler(logging.StreamHandler):
    """Marker type so repeated setup replaces our handler and no one else's."""


def setup_logging(level: str = "INFO") -> None:
    logger = logging.getLogger("trader")
    for handler in list(logger.handlers):
        if isinstance(handler, _TraderHandler):
            logger.removeHandler(handler)

    formatter = logging.Formatter(FORMAT, datefmt="%Y-%m-%dT%H:%M:%S")
    formatter.converter = time.gmtime  # log in UTC

    handler = _TraderHandler(sys.stderr)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(level)
