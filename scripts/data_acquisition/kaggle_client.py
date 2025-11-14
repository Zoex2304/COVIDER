import os
import logging
from pathlib import Path

log = logging.getLogger(__name__)


class KaggleCredentialValidator:
    def __init__(self, kaggle_config_file: Path):
        self.kaggle_config_file = kaggle_config_file

    def validate(self) -> bool:
        if not self.kaggle_config_file.exists():
            log.error(f"Kaggle credentials not found: {self.kaggle_config_file}")
            return False

        log.info(f"Kaggle credentials found: {self.kaggle_config_file}")
        return True


class KaggleApiClient:
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self._api = None

    def initialize(self) -> bool:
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
