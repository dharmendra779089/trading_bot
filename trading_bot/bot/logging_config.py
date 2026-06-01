"""
logging_config.py — Configure root logger to write to both console and a log file.
"""

import logging
import os
from datetime import datetime


def setup_logging(log_dir: str = "logs", level: int = logging.DEBUG) -> str:
    """
    Set up structured logging.

    - Console  → INFO and above (clean, human-readable)
    - File     → DEBUG and above (full detail, timestamped filename)

    Returns the path of the log file created.
    """
    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(log_dir, f"trading_bot_{timestamp}.log")

    fmt = "%(asctime)s [%(levelname)-8s] %(name)s — %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"

    # Root logger
    root = logging.getLogger()
    root.setLevel(level)

    # File handler — verbose
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(fmt, datefmt=datefmt))

    # Console handler — info only
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(levelname)-8s %(message)s"))

    root.addHandler(fh)
    root.addHandler(ch)

    return log_path
