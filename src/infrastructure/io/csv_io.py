# File: src/infrastructure/io/csv_io.py

import logging
from pathlib import Path
import pandas as pd


class CsvDataReader:
    """
    Concrete implementation of DataReader for CSV files.
    
    Single Responsibility: Read CSV files and return DataFrames.
    No business logic, no preprocessing - just I/O.
    """
    
    def __init__(self, base_path: Path):
        self._base_path = base_path
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def read(self, source: str) -> pd.DataFrame:
        """
        Read CSV file from base_path/source.
        
        Args:
            source: Relative filename or path
            
        Returns:
            DataFrame with data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        file_path = self._base_path / source
        self._logger.info(f"Reading CSV from {file_path}")
        
        if not file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")
        
        try:
            # Use explicit dtype for known problematic columns
            df = pd.read_csv(file_path, dtype={'Province/State': str})
            self._logger.info(f"Successfully read {len(df)} rows")
            return df
        except Exception as e:
            self._logger.error(f"Failed to read CSV: {e}")
            raise IOError(f"Cannot read CSV file {file_path}: {e}") from e


class CsvDataWriter:
    """
    Concrete implementation of DataWriter for CSV files.
    
    Single Responsibility: Write DataFrames to CSV files.
    """
    
    def __init__(self, base_path: Path):
        self._base_path = base_path
        self._logger = logging.getLogger(self.__class__.__name__)
        self._ensure_directory()
    
    def _ensure_directory(self) -> None:
        """Ensure the base directory exists."""
        if not self._base_path.exists():
            self._base_path.mkdir(parents=True, exist_ok=True)
            self._logger.info(f"Created directory: {self._base_path}")
    
    def write(self, data: pd.DataFrame, destination: str) -> Path:
        """
        Write DataFrame to CSV file.
        
        Args:
            data: DataFrame to write
            destination: Relative filename or path
            
        Returns:
            Path to written file
            
        Raises:
            IOError: If file cannot be written
        """
        file_path = self._base_path / destination
        self._logger.info(f"Writing CSV to {file_path}")
        
        try:
            data.to_csv(file_path, index=False)
            self._logger.info(f"Successfully wrote {len(data)} rows")
            return file_path
        except Exception as e:
            self._logger.error(f"Failed to write CSV: {e}")
            raise IOError(f"Cannot write CSV file {file_path}: {e}") from e