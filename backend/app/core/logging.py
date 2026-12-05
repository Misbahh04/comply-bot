import logging
import sys


def setup_logging(debug: bool = True) -> logging.Logger:
    """Configure structured application logging."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    return logging.getLogger("complybot")


logger = setup_logging()
