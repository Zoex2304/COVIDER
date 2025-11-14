# File: src/utils/file_handler.py

"""
Utility functions for file and directory manipulation.
"""

import os
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def ensure_directory_exists(dir_path: Path) -> None:
    """
    Checks if a directory exists, and creates it if it doesn't.

    Args:
        dir_path: A Path object representing the directory to check/create.
    """
    if not dir_path.exists():
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            log.info(f"Created directory: {dir_path}")
        except OSError as e:
            log.error(f"Failed to create directory {dir_path}: {e}", exc_info=True)
            # Re-raise the exception to halt execution if a critical dir can't be made
            raise
    else:
        log.debug(f"Directory already exists: {dir_path}")
