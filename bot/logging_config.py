"""
Logging configuration for the trading bot.
Sets up rotating file handler + console output with sensible defaults.
"""

import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging(log_dir: str = "logs", log_level: int = logging.DEBUG) -> logging.Logger:
    """
    Configure logging with both file and console handlers.

    File handler captures everything (DEBUG+) for debugging later.
    Console handler shows INFO+ so the terminal stays clean.

    Args:
        log_dir: directory to store log files
        log_level: minimum level for the file handler

    Returns:
        configured root logger instance
    """
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "trading_bot.log")

    logger = logging.getLogger("trading_bot")
    logger.setLevel(log_level)

    # avoid adding duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    # file handler — rotates at 5MB, keeps 3 backups
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s.%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler = RotatingFileHandler(
        log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(file_fmt)

    # console handler — compact format for readability
    console_fmt = logging.Formatter("%(levelname)-8s | %(message)s")
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # suppress noisy third-party loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)

    return logger
