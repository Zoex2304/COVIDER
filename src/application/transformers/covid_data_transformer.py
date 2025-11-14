# File: src/application/transformers/covid_data_transformer.py

import logging
import pandas as pd
import numpy as np
from typing import Optional


class CovidDataTransformer:
    """Enhanced transformer with comprehensive data processing capabilities"""
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """Main transformation pipeline with all enhancements"""
        self._logger.info("Starting comprehensive data transformation")
        
        # Original transformations
        data = self._remove_sno_column(data)
        data = self._convert_dates(data)
        data = self._fill_missing_province(data)
        data = self._rename_countries(data)
        data = self._fill_numeric_nulls(data)
        data = self._convert_to_int(data)
        data = self._remove_invalid_dates(data)
        
        # NEW: Enhanced transformations
        data = self._add_temporal_features(data)
        data = self._calculate_derived_metrics(data)
        data = self._sort_by_date_and_country(data)
        
        self._logger.info(f"Transformation complete. Output shape: {data.shape}")
        return data
    
    # ==================== ORIGINAL METHODS ====================
    
    def _remove_sno_column(self, data: pd.DataFrame) -> pd.DataFrame:
        if "SNo" in data.columns:
            data = data.drop(columns=["SNo"])
            self._logger.debug("Removed 'SNo' column")
        return data
    
    def _convert_dates(self, data: pd.DataFrame) -> pd.DataFrame:
        date_columns = ["ObservationDate", "Last Update"]
        for col in date_columns:
            if col in data.columns:
                data[col] = pd.to_datetime(data[col], errors="coerce")
                self._logger.debug(f"Converted '{col}' to datetime")
        return data
    
    def _fill_missing_province(self, data: pd.DataFrame) -> pd.DataFrame:
        if "Province/State" in data.columns:
            data["Province/State"] = data["Province/State"].fillna("Unknown")
            self._logger.debug("Filled missing provinces with 'Unknown'")
        return data
    
    def _rename_countries(self, data: pd.DataFrame) -> pd.DataFrame:
        if "Country/Region" in data.columns:
            data["Country/Region"] = data["Country/Region"].replace(
                "Mainland China", "China"
            )
            self._logger.debug("Renamed 'Mainland China' to 'China'")
        return data
    
    def _fill_numeric_nulls(self, data: pd.DataFrame) -> pd.DataFrame:
        numeric_cols = ["Confirmed", "Deaths", "Recovered"]
        for col in numeric_cols:
            if col in data.columns:
                data[col] = data[col].fillna(0)
        self._logger.debug("Filled numeric nulls with 0")
        return data
    
    def _convert_to_int(self, data: pd.DataFrame) -> pd.DataFrame:
        numeric_cols = ["Confirmed", "Deaths", "Recovered"]
        for col in numeric_cols:
            if col in data.columns:
                data[col] = data[col].astype(int)
        self._logger.debug("Converted numeric columns to int")
        return data
    
    def _remove_invalid_dates(self, data: pd.DataFrame) -> pd.DataFrame:
        if "ObservationDate" in data.columns:
            initial_count = len(data)
            data = data.dropna(subset=["ObservationDate"])
            removed = initial_count - len(data)
            if removed > 0:
                self._logger.warning(f"Removed {removed} rows with invalid dates")
        return data
    
    # ==================== NEW ENHANCED METHODS ====================
    
    def _add_temporal_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Add temporal features for time series analysis"""
        if "ObservationDate" not in data.columns:
            return data
        
        self._logger.debug("Adding temporal features")
        
        data["Year"] = data["ObservationDate"].dt.year
        data["Month"] = data["ObservationDate"].dt.month
        data["Day"] = data["ObservationDate"].dt.day
        data["DayOfWeek"] = data["ObservationDate"].dt.dayofweek  # 0=Monday
        data["WeekOfYear"] = data["ObservationDate"].dt.isocalendar().week
        data["Quarter"] = data["ObservationDate"].dt.quarter
        data["DayOfYear"] = data["ObservationDate"].dt.dayofyear
        
        return data
    
    def _calculate_derived_metrics(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate epidemiological metrics"""
        self._logger.debug("Calculating derived metrics")
        
        # Active Cases
        data["Active"] = data["Confirmed"] - data["Deaths"] - data["Recovered"]
        data["Active"] = data["Active"].clip(lower=0)  # Ensure non-negative
        
        # Case Fatality Rate (%)
        data["CFR"] = np.where(
            data["Confirmed"] > 0,
            (data["Deaths"] / data["Confirmed"]) * 100,
            0.0
        )
        
        # Recovery Rate (%)
        data["RecoveryRate"] = np.where(
            data["Confirmed"] > 0,
            (data["Recovered"] / data["Confirmed"]) * 100,
            0.0
        )
        
        # Active Rate (%)
        data["ActiveRate"] = np.where(
            data["Confirmed"] > 0,
            (data["Active"] / data["Confirmed"]) * 100,
            0.0
        )
        
        # Round rates to 2 decimal places
        rate_cols = ["CFR", "RecoveryRate", "ActiveRate"]
        for col in rate_cols:
            data[col] = data[col].round(2)
        
        return data
    
    def _sort_by_date_and_country(self, data: pd.DataFrame) -> pd.DataFrame:
        """Sort data for consistent processing"""
        sort_cols = []
        if "ObservationDate" in data.columns:
            sort_cols.append("ObservationDate")
        if "Country/Region" in data.columns:
            sort_cols.append("Country/Region")
        if "Province/State" in data.columns:
            sort_cols.append("Province/State")
        
        if sort_cols:
            data = data.sort_values(sort_cols).reset_index(drop=True)
            self._logger.debug(f"Sorted by: {sort_cols}")
        
        return data


class TimeSeriesTransformer:
    """
    Transformer responsible for calculating time-series specific metrics.
    
    Adheres to Single Responsibility Principle by focusing solely on 
    temporal calculations. Preserves original DataFrame order while 
    performing grouped operations.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def add_daily_changes(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate daily new cases, deaths, and recoveries per location.
        
        Preserves original DataFrame order while computing differences
        within each geographic group.
        """
        self._logger.info("Calculating daily changes")
        
        if "Country/Region" not in data.columns or "ObservationDate" not in data.columns:
            self._logger.warning("Required columns missing for daily changes")
            return data
        
        # Preserve original index for restoration
        original_index = data.index
        data = data.copy()
        data['_original_order'] = range(len(data))
        
        # Sort for proper diff calculation
        data = data.sort_values(
            ["Country/Region", "Province/State", "ObservationDate"],
            ignore_index=False
        )
        
        # Calculate changes for each location
        group_keys = ["Country/Region", "Province/State"]
        
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            if metric in data.columns:
                # Calculate difference
                data[f"Daily{metric}"] = (
                    data.groupby(group_keys)[metric]
                    .diff()
                    .fillna(0)
                )
                
                # Ensure non-negative (handle data corrections)
                data[f"Daily{metric}"] = data[f"Daily{metric}"].clip(lower=0)
                
                # Convert to integer
                data[f"Daily{metric}"] = data[f"Daily{metric}"].astype(int)
        
        # Restore original order
        data = data.sort_values('_original_order').drop(columns=['_original_order'])
        data.index = original_index
        
        return data
    
    def add_moving_averages(
        self, 
        data: pd.DataFrame, 
        windows: list = [7, 14]
    ) -> pd.DataFrame:
        """
        Calculate moving averages for daily confirmed cases.
        
        Computes rolling averages within each geographic group
        while maintaining the original row order.
        """
        self._logger.info(f"Calculating moving averages: {windows}")
        
        if "DailyConfirmed" not in data.columns:
            data = self.add_daily_changes(data)
        
        # Preserve original order
        original_index = data.index
        data = data.copy()
        data['_original_order'] = range(len(data))
        
        # Sort for proper rolling calculation
        data = data.sort_values(
            ["Country/Region", "Province/State", "ObservationDate"],
            ignore_index=False
        )
        
        group_keys = ["Country/Region", "Province/State"]
        
        for window in windows:
            col_name = f"MA{window}DailyConfirmed"
            
            # Calculate rolling mean
            data[col_name] = (
                data.groupby(group_keys)["DailyConfirmed"]
                .transform(lambda x: x.rolling(window=window, min_periods=1).mean())
                .round(2)
            )
        
        # Restore original order
        data = data.sort_values('_original_order').drop(columns=['_original_order'])
        data.index = original_index
        
        return data
    
    def add_growth_rates(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate percentage growth rates for confirmed, deaths, and recovered.
        
        Computes day-over-day percentage change within each location
        while preserving the original DataFrame structure.
        """
        self._logger.info("Calculating growth rates")
        
        # Preserve original order
        original_index = data.index
        data = data.copy()
        data['_original_order'] = range(len(data))
        
        # Sort for proper shift calculation
        data = data.sort_values(
            ["Country/Region", "Province/State", "ObservationDate"],
            ignore_index=False
        )
        
        group_keys = ["Country/Region", "Province/State"]
        
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            if metric in data.columns:
                prev_col = f"_Prev{metric}"
                rate_col = f"{metric}GrowthRate"
                
                # Get previous day value within group
                data[prev_col] = data.groupby(group_keys)[metric].shift(1)
                
                # Calculate percentage change
                data[rate_col] = np.where(
                    data[prev_col] > 0,
                    ((data[metric] - data[prev_col]) / data[prev_col]) * 100,
                    0.0
                )
                
                # Round to 2 decimal places
                data[rate_col] = data[rate_col].round(2)
                
                # Clean up temporary column
                data = data.drop(columns=[prev_col])
        
        # Restore original order
        data = data.sort_values('_original_order').drop(columns=['_original_order'])
        data.index = original_index
        
        return data
    
    def add_doubling_time(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate doubling time in days based on growth rate.
        
        Formula: doubling_time = log(2) / log(1 + growth_rate/100)
        """
        self._logger.info("Calculating doubling time")
        
        if "ConfirmedGrowthRate" not in data.columns:
            data = self.add_growth_rates(data)
        
        data = data.copy()
        
        # Calculate doubling time
        data["DoublingTime"] = np.where(
            data["ConfirmedGrowthRate"] > 0,
            np.log(2) / np.log(1 + data["ConfirmedGrowthRate"] / 100),
            np.inf
        )
        
        # Cap at 999 for display purposes
        data["DoublingTime"] = data["DoublingTime"].replace(np.inf, 999).round(1)
        
        return data