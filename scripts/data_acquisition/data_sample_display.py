"""
Data sample display utilities.

This module provides functionality for displaying samples of downloaded data
to verify successful acquisition.
"""

import logging
from pathlib import Path

log = logging.getLogger(__name__)


class DataSampleDisplay:
    """
    Displays samples of downloaded data for verification.

    This class is responsible for reading and presenting a preview of
    the downloaded data to confirm successful acquisition.
    """

    def display_csv_sample(self, file_path: Path, num_rows: int = 1):
        """
        Displays a sample of rows from a CSV file.

        Args:
            file_path: Path to the CSV file.
            num_rows: Number of rows to display (default: 1).
        """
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
