"""
Orchestrates the complete data download workflow.

This module coordinates all the components required to download, verify,
and extract data from Kaggle.
"""

import logging
from pathlib import Path

from .file_verifier import FileTypeVerifier
from .zip_extractor import ZipExtractor
from .kaggle_client import KaggleCredentialValidator, KaggleApiClient

log = logging.getLogger(__name__)


class DownloadOrchestrator:
    """
    Orchestrates the complete data download and setup workflow.
    
    This class coordinates the interaction between the Kaggle API client,
    file verifier, and ZIP extractor to handle the complete process of
    downloading and preparing data files.
    """
    
    def __init__(
        self,
        dataset_id: str,
        file_name: str,
        raw_data_dir: Path,
        kaggle_config_file: Path,
        project_root: Path
    ):
        """
        Initializes the orchestrator with all necessary dependencies.
        
        Args:
            dataset_id: Kaggle dataset ID.
            file_name: Name of the file to download.
            raw_data_dir: Directory for raw data storage.
            kaggle_config_file: Path to kaggle.json credentials.
            project_root: Project root directory.
        """
        self.dataset_id = dataset_id
        self.file_name = file_name
        self.raw_data_dir = raw_data_dir
        
        # Initialize components
        self.credential_validator = KaggleCredentialValidator(kaggle_config_file)
        self.kaggle_client = KaggleApiClient(project_root)
        self.file_verifier = FileTypeVerifier()
        self.zip_extractor = ZipExtractor(raw_data_dir)
    
    def execute(self) -> Path:
        """
        Executes the complete download and extraction workflow.
        
        Returns:
            Path to the final extracted/downloaded data file.
            
        Raises:
            RuntimeError: If any step in the process fails.
        """
        log.info("Starting data download orchestration")
        
        # Step 1: Validate credentials
        if not self.credential_validator.validate():
            raise RuntimeError("Kaggle credentials validation failed")
        
        # Step 2: Initialize Kaggle API
        if not self.kaggle_client.initialize():
            raise RuntimeError("Kaggle API initialization failed")
        
        # Step 3: Download from Kaggle
        self._download_data()
        
        # Step 4: Process the downloaded file
        final_file = self._process_downloaded_file()
        
        log.info(f"Data download orchestration complete: {final_file}")
        return final_file
    
    def _download_data(self):
        """
        Downloads the data file from Kaggle.
        
        Raises:
            RuntimeError: If download fails.
        """
        print(f"Downloading '{self.file_name}' from dataset '{self.dataset_id}'...")
        
        try:
            self.kaggle_client.download_file(
                dataset_id=self.dataset_id,
                file_name=self.file_name,
                destination_path=self.raw_data_dir,
                force_overwrite=True
            )
            print("Download complete.")
            
        except Exception as e:
            print(f"\n--- Download Failed ---")
            print("Please verify:")
            print("1. Your kaggle.json credentials are correct")
            print("2. You have accepted the dataset terms on Kaggle's website")
            print(f"Error: {e}")
            raise
    
    def _process_downloaded_file(self) -> Path:
        """
        Processes the downloaded file by detecting its type and extracting if needed.
        
        This method handles three scenarios:
        1. Properly named ZIP file (.csv.zip)
        2. Misnamed ZIP file (.csv that's actually a ZIP)
        3. Direct CSV file (actual CSV)
        
        Returns:
            Path to the final processed file.
            
        Raises:
            FileNotFoundError: If the downloaded file cannot be found.
            ValueError: If the file format is invalid.
        """
        print("Processing downloaded file...")
        
        # Check for properly named ZIP
        zip_file_path = self.raw_data_dir / f"{self.file_name}.zip"
        if zip_file_path.exists():
            print(f"Found ZIP archive: {zip_file_path.name}")
            return self._extract_proper_zip(zip_file_path)
        
        # Check for direct file (could be CSV or misnamed ZIP)
        direct_file_path = self.raw_data_dir / self.file_name
        if not direct_file_path.exists():
            log.error(f"No downloaded file found at {direct_file_path}")
            raise FileNotFoundError(f"Downloaded file not found: {direct_file_path}")
        
        # Determine if it's a misnamed ZIP or actual CSV
        if self.file_verifier.is_zip_file(direct_file_path):
            print(f"Detected misnamed ZIP file: {self.file_name}")
            return self._extract_misnamed_zip(direct_file_path)
        else:
            return self._verify_csv_file(direct_file_path)
    
    def _extract_proper_zip(self, zip_path: Path) -> Path:
        """
        Extracts a properly named ZIP file.
        
        Args:
            zip_path: Path to the ZIP file.
            
        Returns:
            Path to the extracted file.
        """
        print(f"Extracting {zip_path.name}...")
        extracted_file = self.zip_extractor.extract(zip_path)
        print(f"Extraction complete: {extracted_file.name}")
        return extracted_file
    
    def _extract_misnamed_zip(self, misnamed_path: Path) -> Path:
        """
        Extracts a misnamed ZIP file.
        
        Args:
            misnamed_path: Path to the misnamed file.
            
        Returns:
            Path to the extracted file.
        """
        print(f"Extracting misnamed ZIP: {misnamed_path.name}...")
        extracted_file = self.zip_extractor.extract_misnamed(
            misnamed_path,
            self.file_name
        )
        print(f"Extraction complete: {extracted_file.name}")
        return extracted_file
    
    def _verify_csv_file(self, csv_path: Path) -> Path:
        """
        Verifies that a file is a valid CSV.
        
        Args:
            csv_path: Path to the CSV file.
            
        Returns:
            Path to the verified CSV file.
            
        Raises:
            ValueError: If the file is not a valid CSV.
        """
        is_valid, description = self.file_verifier.verify_csv(csv_path)
        
        if not is_valid:
            log.error(f"CSV verification failed: {description}")
            raise ValueError(f"Invalid CSV file: {description}")
        
        print(f"File verified: {description}")
        return csv_path