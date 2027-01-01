"""Log tizimi: aylanuvchi fayl + konsol. Vaqtlar UTC da yoziladi."""

from __future__ import annotations

import logging
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "trading_lab"


def get_logger() -> logging.Logger:
    return logging.getLogger(LOGGER_NAME)


def setup_logging(log_dir: Path, filename: str = "bot.log", console: bool = True) -> logging.Logger:
    """Logni sozlaydi. Har bir jarayon (bot, panel) o'z fayliga yozadi."""
    logger = get_logger()
    if logger.handlers:
        return logger
    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("%(asctime)sZ | %(levelname)-8s | %(message)s", "%Y-%m-%d %H:%M:%S")
    formatter.converter = time.gmtime

    handlers: list[logging.Handler] = [
        RotatingFileHandler(log_dir / filename, maxBytes=5_000_000, backupCount=5, encoding="utf-8")
    ]
    if console:
        handlers.append(logging.StreamHandler(sys.stdout))
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger
