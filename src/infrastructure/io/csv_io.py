# ===================================================================
# File: src/infrastructure/io/csv_io.py
# FIXED: Parse date columns automatically when reading CSV files
# ===================================================================

import logging
from pathlib import Path
import pandas as pd


class CsvDataReader:
    """
    Reads CSV data from the file system with automatic date parsing.
    
    Responsibility: Handle CSV file reading with proper data type conversion,
    ensuring date columns are parsed as datetime objects.
    """
    
    def __init__(self, base_path: Path):
        self._base_path = base_path
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def read(self, source: str) -> pd.DataFrame:
        """
        Read CSV file and return DataFrame with proper data types.
        
        Args:
            source: Filename relative to base_path
            
        Returns:
            DataFrame with parsed date columns
            
        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        file_path = self._base_path / source
        self._logger.info(f"Reading CSV from {file_path}")
        
        if not file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")
        
        try:
            # FIXED: Parse date columns automatically without deprecated parameter
            df = pd.read_csv(
                file_path,
                dtype={'Province/State': str},
                parse_dates=['ObservationDate', 'Last Update'],
                low_memory=False
            )
            
            self._logger.info(f"Successfully read {len(df)} rows")
            return df
            
        except ValueError as e:
            # If parse_dates fails (columns don't exist), try without date parsing
            self._logger.warning(f"Could not parse dates, reading without date parsing: {e}")
            try:
                df = pd.read_csv(
                    file_path,
                    dtype={'Province/State': str},
                    low_memory=False
                )
                self._logger.info(f"Successfully read {len(df)} rows (without date parsing)")
                return df
            except Exception as inner_e:
                self._logger.error(f"Failed to read CSV: {inner_e}")
                raise IOError(f"Cannot read CSV file {file_path}: {inner_e}") from inner_e
                
        except Exception as e:
            self._logger.error(f"Failed to read CSV: {e}")
            raise IOError(f"Cannot read CSV file {file_path}: {e}") from e


class CsvDataWriter:
    """
    Writes DataFrame data to CSV files.
    
    Responsibility: Handle CSV file writing with proper directory management.
    """
    
    def __init__(self, base_path: Path):
        self._base_path = base_path
        self._logger = logging.getLogger(self.__class__.__name__)
        self._ensure_directory()
    
    def _ensure_directory(self) -> None:
        """Create base directory if it doesn't exist."""
        if not self._base_path.exists():
            self._base_path.mkdir(parents=True, exist_ok=True)
            self._logger.info(f"Created directory: {self._base_path}")
    
    def write(self, data: pd.DataFrame, destination: str) -> Path:
        """
        Write DataFrame to CSV file.
        
        Args:
            data: DataFrame to write
            destination: Filename relative to base_path
            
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