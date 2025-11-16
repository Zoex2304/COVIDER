import logging
from pathlib import Path

from .file_verifier import FileTypeVerifier
from .zip_extractor import ZipExtractor
from .kaggle_client import KaggleCredentialValidator, KaggleApiClient

log = logging.getLogger(__name__)


class DownloadOrchestrator:
    
    def __init__(
        self,
        dataset_id: str,
        file_name: str,
        raw_data_dir: Path,
        kaggle_config_file: Path,
        project_root: Path,
        output_name: str = None
    ):
        self.dataset_id = dataset_id
        self.file_name = file_name
        self.raw_data_dir = raw_data_dir
        self.output_name = output_name
        
        # Initialize components
        self.credential_validator = KaggleCredentialValidator(kaggle_config_file)
        self.kaggle_client = KaggleApiClient(project_root)
        self.file_verifier = FileTypeVerifier()
        self.zip_extractor = ZipExtractor(raw_data_dir)
    
    def execute(self) -> Path:
        log.info("Starting data download orchestration")
        
        # Step 1: Validate credentials
        if not self.credential_validator.validate():
            raise RuntimeError("Kaggle credentials validation failed")
        
        # Step 2: Initialize Kaggle API
        if not self.kaggle_client.initialize():
            raise RuntimeError("Kaggle API initialization failed")
        
        # Step 3: Download from Kaggle
        self._download_data()
        
        # Step 4: Process file
        final_file = self._process_downloaded_file()

        # Step 5: Rename output if requested
        final_file = self._apply_output_name(final_file)
        
        log.info(f"Data download orchestration complete: {final_file}")
        return final_file
    
    def _download_data(self):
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
        print("Processing downloaded file...")
        
        # Check for properly named ZIP
        zip_file_path = self.raw_data_dir / f"{self.file_name}.zip"
        if zip_file_path.exists():
            print(f"Found ZIP archive: {zip_file_path.name}")
            return self._extract_proper_zip(zip_file_path)
        
        # Check for direct file (CSV or misnamed ZIP)
        direct_file_path = self.raw_data_dir / self.file_name
        if not direct_file_path.exists():
            # FIX: Check for URL-encoded filename (spaces become %20)
            encoded_name = self.file_name.replace(" ", "%20")
            encoded_file_path = self.raw_data_dir / encoded_name
            
            if encoded_file_path.exists():
                print(f"Found URL-encoded file: {encoded_file_path.name}")
                # Rename to original filename
                encoded_file_path.rename(direct_file_path)
                return self._verify_csv_file(direct_file_path)
            else:
                # FIX: List all files in directory for debugging
                available_files = list(self.raw_data_dir.glob("*"))
                log.error(f"No downloaded file found. Available files: {[f.name for f in available_files]}")
                raise FileNotFoundError(f"Downloaded file not found: {self.file_name}. Available: {[f.name for f in available_files]}")
        
        # Determine file type
        if self.file_verifier.is_zip_file(direct_file_path):
            print(f"Detected misnamed ZIP file: {self.file_name}")
            return self._extract_misnamed_zip(direct_file_path)
        else:
            return self._verify_csv_file(direct_file_path)
    
    def _extract_proper_zip(self, zip_path: Path) -> Path:
        print(f"Extracting {zip_path.name}...")
        extracted_file = self.zip_extractor.extract(zip_path)
        print(f"Extraction complete: {extracted_file.name}")
        return extracted_file
    
    def _extract_misnamed_zip(self, misnamed_path: Path) -> Path:
        print(f"Extracting misnamed ZIP: {misnamed_path.name}...")
        extracted_file = self.zip_extractor.extract_misnamed(
            misnamed_path,
            self.file_name
        )
        print(f"Extraction complete: {extracted_file.name}")
        return extracted_file
    
    def _verify_csv_file(self, csv_path: Path) -> Path:
        is_valid, description = self.file_verifier.verify_csv(csv_path)
        
        if not is_valid:
            log.error(f"CSV verification failed: {description}")
            raise ValueError(f"Invalid CSV file: {description}")
        
        print(f"File verified: {description}")
        return csv_path

    def _apply_output_name(self, final_file: Path) -> Path:
        """
        Rename the final file if --output was provided.
        """
        if not self.output_name:
            return final_file
        
        new_path = final_file.with_name(f"{self.output_name}{final_file.suffix}")
        final_file.rename(new_path)

        print(f"Output renamed to: {new_path.name}")
        return new_path