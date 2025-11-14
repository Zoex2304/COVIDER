"""
Kaggle API client wrapper.

This module provides a clean interface to the Kaggle API for downloading datasets.
"""

import os
import logging
from pathlib import Path

log = logging.getLogger(__name__)


class KaggleCredentialValidator:
    """
    Validates Kaggle API credentials.

    This class is responsible for checking that the necessary Kaggle
    authentication files exist before attempting to use the API.
    """

    def __init__(self, kaggle_config_file: Path):
        """
        Initializes the validator.

        Args:
            kaggle_config_file: Path to the kaggle.json credentials file.
        """
        self.kaggle_config_file = kaggle_config_file

    def validate(self) -> bool:
        """
        Validates that Kaggle credentials are available.

        Returns:
            True if credentials exist, False otherwise.
        """
        if not self.kaggle_config_file.exists():
            log.error(f"Kaggle credentials not found: {self.kaggle_config_file}")
            return False

        log.info(f"Kaggle credentials found: {self.kaggle_config_file}")
        return True


class KaggleApiClient:
    """
    Client for interacting with the Kaggle API.

    This class wraps the Kaggle API and provides a clean interface for
    downloading dataset files.
    """

    def __init__(self, config_dir: Path):
        """
        Initializes the Kaggle API client.

        Args:
            config_dir: Directory containing the kaggle.json file.
        """
        self.config_dir = config_dir
        self._api = None

    def initialize(self) -> bool:
        """
        Initializes the Kaggle API and authenticates.

        Returns:
            True if initialization succeeded, False otherwise.
        """
        # Set environment variable for Kaggle config location
        os.environ["KAGGLE_CONFIG_DIR"] = str(self.config_dir)

        try:
            import kaggle

            self._api = kaggle.api
            self._api.authenticate()
            log.info("Kaggle API authenticated successfully")
            return True

        except ImportError:
            log.error("Kaggle library not installed")
            return False
        except Exception as e:
            log.error(f"Failed to initialize Kaggle API: {e}")
            return False

    def download_file(
        self,
        dataset_id: str,
        file_name: str,
        destination_path: Path,
        force_overwrite: bool = True,
    ):
        """
        Downloads a specific file from a Kaggle dataset.

        Args:
            dataset_id: The Kaggle dataset ID (e.g., 'user/dataset-name').
            file_name: The specific file to download.
            destination_path: Directory where the file will be saved.
            force_overwrite: Whether to overwrite existing files.

        Raises:
            RuntimeError: If the API is not initialized or download fails.
        """
        if self._api is None:
            log.error("Kaggle API not initialized")
            raise RuntimeError("Kaggle API not initialized. Call initialize() first.")

        log.info(f"Downloading '{file_name}' from dataset '{dataset_id}'")

        try:
            self._api.dataset_download_file(
                dataset=dataset_id,
                file_name=file_name,
                path=destination_path,
                force=force_overwrite,
                quiet=False,
            )
            log.info(f"Download complete: {file_name}")

        except Exception as e:
            log.error(f"Failed to download file from Kaggle: {e}", exc_info=True)
            raise RuntimeError(f"Kaggle download failed: {e}")
