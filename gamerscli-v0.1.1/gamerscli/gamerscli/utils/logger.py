"""
GamersCLI - Logger Utility
Handles file + console logging for all operations.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


LOG_DIR = Path(os.environ.get("APPDATA", Path.home())) / "GamersCLI" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / f"gamerscli_{datetime.now().strftime('%Y%m%d')}.log"


def get_logger(name: str = "gamerscli") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # File handler — full debug info
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))

    logger.addHandler(fh)
    return logger


logger = get_logger()
