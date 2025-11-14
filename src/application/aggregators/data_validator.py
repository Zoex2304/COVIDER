# File: src/application/aggregators/data_validator.py

import logging
import pandas as pd
import numpy as np


class DataColumnValidator:
    """
    Ensures required derived columns exist in COVID data.
    
    This class adheres to the Single Responsibility Principle by providing
    one clear purpose: validating and ensuring data completeness before aggregation.
    It prevents aggregators from failing due to missing derived columns.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def ensure_derived_columns(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure all derived columns exist in the dataset.
        
        This is the main entry point for validating data before aggregation.
        It delegates to specific validators for each category of columns.
        """
        data = self._ensure_active_column(data)
        data = self._ensure_rate_columns(data)
        return data
    
    def _ensure_active_column(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure Active cases column exists.
        
        Active = Confirmed - Deaths - Recovered (non-negative)
        """
        if "Active" in data.columns:
            return data
        
        self._logger.debug("Calculating missing 'Active' column")
        
        data = data.copy()
        data["Active"] = (
            data["Confirmed"] - data["Deaths"] - data["Recovered"]
        ).clip(lower=0)
        
        return data
    
    def _ensure_rate_columns(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure CFR and RecoveryRate columns exist.
        
        CFR = (Deaths / Confirmed) * 100
        RecoveryRate = (Recovered / Confirmed) * 100
        """
        data = data.copy()
        
        if "CFR" not in data.columns:
            self._logger.debug("Calculating missing 'CFR' column")
            data["CFR"] = np.where(
                data["Confirmed"] > 0,
                (data["Deaths"] / data["Confirmed"]) * 100,
                0.0
            ).round(2)
        
        if "RecoveryRate" not in data.columns:
            self._logger.debug("Calculating missing 'RecoveryRate' column")
            data["RecoveryRate"] = np.where(
                data["Confirmed"] > 0,
                (data["Recovered"] / data["Confirmed"]) * 100,
                0.0
            ).round(2)
        
        if "ActiveRate" not in data.columns:
            self._logger.debug("Calculating missing 'ActiveRate' column")
            # Ensure Active exists first
            if "Active" not in data.columns:
                data = self._ensure_active_column(data)
            
            data["ActiveRate"] = np.where(
                data["Confirmed"] > 0,
                (data["Active"] / data["Confirmed"]) * 100,
                0.0
            ).round(2)
        
        return data
    
    def validate_required_base_columns(self, data: pd.DataFrame) -> None:
        """
        Validate that base columns exist before any processing.
        
        Raises:
            ValueError: If required base columns are missing
        """
        required = ["Confirmed", "Deaths", "Recovered", "ObservationDate", "Country/Region"]
        missing = [col for col in required if col not in data.columns]
        
        if missing:
            raise ValueError(f"Missing required columns: {missing}")