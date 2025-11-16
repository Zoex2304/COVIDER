import sys
import argparse
import logging
import bootstrap  # <-- Import the new bootstrap module first

# --- Bootstrap Project Paths ---
# This single call sets up sys.path to find both 'src' and 'scripts'
project_root, src_dir = bootstrap.setup_project_paths()
# -------------------------------

try:
    from config import settings
    from utils.file_handler import ensure_directory_exists
    from utils.logger import setup_logging
except ImportError as e:
    print(f"Error: Could not import necessary modules from '{src_dir}'")
    print(f"Details: {e}")
    print("Please ensure __init__.py files exist in 'src', 'src/config', and 'src/utils'.")
    sys.exit(1)

# Import data acquisition components
try:
    from data_acquisition.download_orchestrator import DownloadOrchestrator
    from data_acquisition.data_sample_display import DataSampleDisplay
except ImportError as e:
    print(f"Error: Could not import data acquisition modules from '{project_root / 'scripts'}'")
    print(f"Details: {e}")
    print("Please ensure the scripts/data_acquisition/ directory exists with all required files.")
    sys.exit(1)

# Configure logging
setup_logging(log_dir=settings.LOGS_DIR)
log = logging.getLogger(__name__)


class DataAcquisitionService:
    
    def __init__(self, dataset_id: str, file_name: str, output_name: str):
        self.dataset_id = dataset_id
        self.file_name = file_name
        self.output_name = output_name
        self.sample_display = DataSampleDisplay()
    
    def execute(self):
        print("=" * 60)
        print("DATA ACQUISITION SERVICE")
        print("=" * 60)
        log.info("Starting data acquisition service")
        
        try:
            # Step 1: Ensure directories exist
            self._ensure_directories()
            
            # Step 2: Download and process data
            orchestrator = self._create_orchestrator()
            final_file = orchestrator.execute()
            
            # Step 3: Display sample
            self.sample_display.display_csv_sample(final_file)
            
            print("=" * 60)
            log.info("Data acquisition service completed successfully")
            
        except Exception as e:
            log.error(f"Data acquisition failed: {e}", exc_info=True)
            print("\n" + "=" * 60)
            print("DATA ACQUISITION FAILED")
            print("=" * 60)
            print(f"Error: {e}")
            sys.exit(1)
    
    def _ensure_directories(self):
        print("\n[1/3] Setting up directories...")
        log.info("Ensuring data directories exist")
        
        ensure_directory_exists(settings.DATA_DIR)
        ensure_directory_exists(settings.RAW_DATA_DIR)
        ensure_directory_exists(settings.PROCESSED_DATA_DIR)
        ensure_directory_exists(settings.REPORTS_DIR)
        
        print("✓ Directories verified")
    
    def _create_orchestrator(self) -> DownloadOrchestrator:
        print("\n[2/3] Downloading and processing data...")
        
        return DownloadOrchestrator(
            dataset_id=self.dataset_id,
            file_name=self.file_name,
            output_name=self.output_name,
            raw_data_dir=settings.RAW_DATA_DIR,
            kaggle_config_file=settings.KAGGLE_CONFIG_FILE,
            project_root=settings.PROJECT_ROOT
        )


def main():
    parser = argparse.ArgumentParser(
        description="Download and set up raw data from Kaggle.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--dataset",
        required=True,
        help="Kaggle dataset ID (e.g., 'sudalairajkumar/novel-corona-virus-2019-dataset')"
    )
    parser.add_argument(
        "--filename",
        required=True,
        help="File to download from the dataset (e.g., 'covid_19_data.csv')"
    )
    parser.add_argument(
        "--output",
        required=False,
        default=None,
        help="Custom name for output file (without extension)."
    )
    
    args = parser.parse_args()
    
    service = DataAcquisitionService(args.dataset, args.filename, args.output)
    service.execute()


if __name__ == "__main__":
    main()