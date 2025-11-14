import os
import zipfile
import logging
from pathlib import Path

log = logging.getLogger(__name__)


class ZipExtractor:
    def __init__(self, target_directory: Path):
        self.target_directory = target_directory

    def extract(self, zip_path: Path) -> Path:
        log.info(f"Extracting ZIP file: {zip_path}")

        try:
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(self.target_directory)

            log.info(f"Successfully extracted to '{self.target_directory}'")

            # Clean up the ZIP file
            self._remove_file(zip_path)

            return self._get_extracted_file(zip_path)

        except zipfile.BadZipFile:
            log.error(f"Invalid ZIP file: {zip_path}")
            raise ValueError(f"Invalid ZIP file: {zip_path}")

    def extract_misnamed(self, misnamed_path: Path, expected_name: str) -> Path:
        log.info(f"Extracting misnamed ZIP: {misnamed_path}")

        # Temporarily rename to .zip extension for extraction
        temp_zip_path = misnamed_path.with_suffix(misnamed_path.suffix + ".temp.zip")
        misnamed_path.rename(temp_zip_path)

        try:
            with zipfile.ZipFile(temp_zip_path, "r") as zip_ref:
                zip_ref.extractall(self.target_directory)

            log.info(
                f"Successfully extracted misnamed ZIP to '{self.target_directory}'"
            )

            # Clean up the temporary ZIP
            self._remove_file(temp_zip_path)

            # Return the extracted file
            extracted_file = self.target_directory / expected_name
            if not extracted_file.exists():
                log.error(f"Expected file not found after extraction: {extracted_file}")
                raise FileNotFoundError(
                    f"Expected extracted file not found: {extracted_file}"
                )

            return extracted_file

        except zipfile.BadZipFile:
            log.error(f"File appeared to be ZIP but extraction failed: {misnamed_path}")
            # Restore original name if extraction fails
            if temp_zip_path.exists():
                temp_zip_path.rename(misnamed_path)
            raise ValueError(f"Invalid ZIP file: {misnamed_path}")

    def _remove_file(self, file_path: Path):
        try:
            os.remove(file_path)
            log.info(f"Removed temporary file: {file_path}")
        except Exception as e:
            log.warning(f"Could not remove temporary file {file_path}: {e}")

    def _get_extracted_file(self, zip_path: Path) -> Path:
        # Assume the extracted file has the same name as the ZIP minus .zip
        expected_name = zip_path.stem
        extracted_file = self.target_directory / expected_name

        if not extracted_file.exists():
            log.error(f"Expected file not found after extraction: {extracted_file}")
            raise FileNotFoundError(
                f"Expected extracted file not found: {extracted_file}"
            )

        return extracted_file
