"""
ZIP file extraction utilities.

This module handles extraction of ZIP archives, including those that have
been misnamed by external APIs.
"""

import os
import zipfile
import logging
from pathlib import Path

log = logging.getLogger(__name__)


class ZipExtractor:
    """
    Handles extraction of ZIP archives.

    This class is responsible for extracting ZIP files and cleaning up
    temporary files. It can handle both properly named and misnamed ZIP files.
    """

    def __init__(self, target_directory: Path):
        """
        Initializes the ZipExtractor.

        Args:
            target_directory: Directory where files will be extracted.
        """
        self.target_directory = target_directory

    def extract(self, zip_path: Path) -> Path:
        """
        Extracts a properly named ZIP file.

        Args:
            zip_path: Path to the ZIP file.

        Returns:
            Path to the extracted file.

        Raises:
            ValueError: If the file is not a valid ZIP archive.
            FileNotFoundError: If the expected extracted file is not found.
        """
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
        """
        Extracts a ZIP file that was misnamed with the wrong extension.

        This handles cases where the Kaggle API downloads a ZIP but names it
        with a .csv extension instead of .csv.zip.

        Args:
            misnamed_path: Path to the misnamed ZIP file.
            expected_name: The expected name of the file inside the ZIP.

        Returns:
            Path to the extracted file.

        Raises:
            ValueError: If the file is not a valid ZIP archive.
            FileNotFoundError: If the expected extracted file is not found.
        """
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
        """
        Safely removes a file.

        Args:
            file_path: Path to the file to remove.
        """
        try:
            os.remove(file_path)
            log.info(f"Removed temporary file: {file_path}")
        except Exception as e:
            log.warning(f"Could not remove temporary file {file_path}: {e}")

    def _get_extracted_file(self, zip_path: Path) -> Path:
        """
        Determines the path to the extracted file based on the ZIP name.

        Args:
            zip_path: Path to the original ZIP file.

        Returns:
            Path to the extracted file.

        Raises:
            FileNotFoundError: If the expected extracted file is not found.
        """
        # Assume the extracted file has the same name as the ZIP minus .zip
        expected_name = zip_path.stem
        extracted_file = self.target_directory / expected_name

        if not extracted_file.exists():
            log.error(f"Expected file not found after extraction: {extracted_file}")
            raise FileNotFoundError(
                f"Expected extracted file not found: {extracted_file}"
            )

        return extracted_file
