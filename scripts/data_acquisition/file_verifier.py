import logging
from pathlib import Path

log = logging.getLogger(__name__)


class FileTypeVerifier:
    def is_zip_file(self, file_path: Path) -> bool:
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
