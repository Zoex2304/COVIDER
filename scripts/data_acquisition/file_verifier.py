"""
File type verification and validation.

This module is responsible for determining the actual type of downloaded files
and validating their integrity.
"""

import logging
from pathlib import Path

log = logging.getLogger(__name__)


class FileTypeVerifier:
    """
    Verifies the actual type of a file by inspecting its content.

    This class handles detection of misnamed files (e.g., ZIP files
    incorrectly named with .csv extension).
    """

    def is_zip_file(self, file_path: Path) -> bool:
        """
        Checks if a file is actually a ZIP archive by reading its magic number.

        ZIP files begin with the magic number 'PK' (0x504B).

        Args:
            file_path: Path to the file to check.

        Returns:
            True if the file is a ZIP archive, False otherwise.
        """
        if not file_path.exists():
            log.warning(f"File does not exist: {file_path}")
            return False

        try:
            with open(file_path, "rb") as f:
                header = f.read(2)

            is_zip = header == b"PK"
            if is_zip:
                log.info(f"File identified as ZIP: {file_path}")
            return is_zip

        except Exception as e:
            log.error(f"Error reading file header for {file_path}: {e}")
            return False

    def verify_csv(self, file_path: Path) -> tuple[bool, str]:
        """
        Verifies if a file is actually a valid CSV or text file.

        Attempts to read the file as UTF-8 text and checks if it contains
        readable content.

        Args:
            file_path: Path to the file to verify.

        Returns:
            Tuple of (is_valid, description) where is_valid is True if the
            file can be read as text, and description provides details.
        """
        if not file_path.exists():
            return False, "File does not exist"

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                first_line = f.readline()

            if first_line.strip():
                log.info(f"File verified as valid CSV: {file_path}")
                return True, "Valid text/CSV file"

            log.warning(f"File appears empty: {file_path}")
            return False, "File appears empty"

        except UnicodeDecodeError:
            log.warning(f"File is binary, not CSV: {file_path}")
            return False, "Binary file (not a CSV)"
        except Exception as e:
            log.error(f"Error verifying CSV {file_path}: {e}")
            return False, f"Error reading file: {e}"
