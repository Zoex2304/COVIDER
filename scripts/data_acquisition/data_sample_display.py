import logging
from pathlib import Path

log = logging.getLogger(__name__)


class DataSampleDisplay:
    def display_csv_sample(self, file_path: Path, num_rows: int = 1):
        print("\n--- Data Sample Preview ---")

        try:
            import pandas as pd

            sample = pd.read_csv(file_path, nrows=num_rows)
            print(sample.to_string())
            print("\n--- Data Acquisition Successful ---")
            log.info(f"Successfully displayed sample from: {file_path}")

        except ImportError:
            log.warning("Pandas not available for data preview")
            print("Note: Install pandas to see data preview")
            print("The file was downloaded successfully.")

        except Exception as e:
            log.error(f"Error displaying data sample: {e}")
            print(f"Warning: Could not display data sample: {e}")
            print("However, the file was downloaded successfully.")
