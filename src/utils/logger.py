# File: src/utils/logger.py

"""
Configures the application-wide logger.
"""

import logging
import logging.config
import sys
from pathlib import Path
from typing import Optional




def setup_logging(log_dir: Optional[Path] = None, log_level: int = logging.INFO) -> None:
    """
    Configures the root logger for the application.

    Args:
        log_dir: The directory to store log files. If None, only logs to console.
        log_level: The minimum logging level (e.g., logging.INFO, logging.DEBUG).
    """
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s (%(filename)s:%(lineno)d)",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "standard",
                "level": log_level,
                "stream": sys.stdout,
            },
        },
        "root": {
            "handlers": ["console"],
            "level": log_level,
        },
    }

    # Add file handler if log_dir is provided
    if log_dir:
        try:
            # Self-contained directory creation
            if not log_dir.exists():
                log_dir.mkdir(parents=True, exist_ok=True)

            log_file = log_dir / "app.log"

            logging_config["handlers"]["file"] = {
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "standard",
                "level": log_level,
                "filename": log_file,
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf-8",
            }
            logging_config["root"]["handlers"].append("file")
        except Exception as e:
            logging.basicConfig(level=log_level)  # Basic config for console
            logging.error(f"Failed to configure file logging: {e}", exc_info=True)
            return

    logging.config.dictConfig(logging_config)

