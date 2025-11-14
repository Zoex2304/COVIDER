# File: src/application/transformers/covid_data_transformer.py

import logging
import pandas as pd
from src.domain.services import DataTransformer


class CovidDataTransformer(DataTransformer):
    """
    Concrete implementation of DataTransformer for COVID-19 data.
    
    Single Responsibility: Apply domain-specific transformation rules
    to clean and standardize COVID-19 data.
    
    This class contains pure business logic with no I/O concerns.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all transformation rules to the data.
        
        This is a template method that orchestrates the transformation steps.
        Each step is a separate method following Single Responsibility.
        """
        self._logger.info(f"Starting transformation. Initial shape: {data.shape}")
        
        df = data.copy()
        
        df = self._remove_unnecessary_columns(df)
        df = self._standardize_date_columns(df)
        df = self._standardize_text_columns(df)
        df = self._standardize_numeric_columns(df)
        df = self._remove_invalid_records(df)
        
        self._logger.info(f"Transformation complete. Final shape: {df.shape}")
        return df
    
    def _remove_unnecessary_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove columns that serve no analytical purpose."""
        if "SNo" in df.columns:
            df = df.drop(columns=["SNo"])
            self._logger.debug("Removed 'SNo' column")
        return df
    
    def _standardize_date_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert date strings to proper datetime objects."""
        date_columns = ["ObservationDate", "Last Update"]
        
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
                self._logger.debug(f"Converted '{col}' to datetime")
        
        return df
    
    def _standardize_text_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize text data for consistency."""
        # Fill missing provinces
        if "Province/State" in df.columns:
            df["Province/State"] = df["Province/State"].fillna("Unknown")
        
        # Standardize country names
        if "Country/Region" in df.columns:
            df["Country/Region"] = df["Country/Region"].replace(
                "Mainland China", "China"
            )
        
        self._logger.debug("Standardized text columns")
        return df
    
    def _standardize_numeric_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ensure numeric columns are properly typed and filled."""
        numeric_cols = ["Confirmed", "Deaths", "Recovered"]
        
        for col in numeric_cols:
            if col in df.columns:
                # Fill missing values with 0 (business rule: missing = not reported = 0)
                df[col] = df[col].fillna(0)
                # Convert to integer (case counts must be whole numbers)
                df[col] = df[col].astype(int)
        
        self._logger.debug("Standardized numeric columns")
        return df
    
    def _remove_invalid_records(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove records that cannot be used for analysis."""
        # Records without observation dates are useless
        if "ObservationDate" in df.columns:
            initial_count = len(df)
            df = df.dropna(subset=["ObservationDate"])
            removed = initial_count - len(df)
            if removed > 0:
                self._logger.debug(f"Removed {removed} records with missing dates")
        
        return df