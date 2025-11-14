# File: src/application/aggregators/temporal_aggregator.py

import logging
import pandas as pd
from typing import Dict, List
from datetime import datetime
from src.application.aggregators.data_validator import DataColumnValidator


class TemporalAggregator:
    """
    Aggregate COVID data over time periods.
    
    This class follows the Single Responsibility Principle by focusing solely
    on temporal aggregation operations. It delegates data validation to
    DataColumnValidator to maintain separation of concerns.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._validator = DataColumnValidator()
    
    def aggregate_daily_global(self, data: pd.DataFrame) -> pd.DataFrame:
        """Aggregate global statistics by day"""
        self._logger.info("Aggregating daily global statistics")
        
        # Ensure derived columns exist (defensive programming)
        data = self._validator.ensure_derived_columns(data)
        
        daily = data.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index()
        
        # Calculate daily changes
        for col in ["Confirmed", "Deaths", "Recovered"]:
            daily[f"Daily{col}"] = daily[col].diff().fillna(0).astype(int)
            daily[f"Daily{col}"] = daily[f"Daily{col}"].clip(lower=0)
        
        # Calculate rates
        daily["CFR"] = (daily["Deaths"] / daily["Confirmed"] * 100).round(2)
        daily["RecoveryRate"] = (daily["Recovered"] / daily["Confirmed"] * 100).round(2)
        
        return daily
    
    def aggregate_daily_by_country(self, data: pd.DataFrame) -> pd.DataFrame:
        """Aggregate statistics by day and country"""
        self._logger.info("Aggregating daily by country")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        daily_country = data.groupby(["ObservationDate", "Country/Region"]).agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index()
        
        # Calculate daily changes per country
        daily_country = daily_country.sort_values(["Country/Region", "ObservationDate"])
        
        for col in ["Confirmed", "Deaths", "Recovered"]:
            daily_country[f"Daily{col}"] = daily_country.groupby(
                "Country/Region"
            )[col].diff().fillna(0).astype(int)
            daily_country[f"Daily{col}"] = daily_country[f"Daily{col}"].clip(lower=0)
        
        return daily_country
    
    def aggregate_weekly(self, data: pd.DataFrame) -> pd.DataFrame:
        """Aggregate by week"""
        self._logger.info("Aggregating weekly statistics")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        # Ensure temporal columns exist
        if "Year" not in data.columns or "WeekOfYear" not in data.columns:
            data = data.copy()
            data["Year"] = data["ObservationDate"].dt.year
            data["WeekOfYear"] = data["ObservationDate"].dt.isocalendar().week
        
        weekly = data.groupby(["Year", "WeekOfYear"]).agg({
            "Confirmed": "max",
            "Deaths": "max",
            "Recovered": "max",
            "Active": "max"
        }).reset_index()
        
        # Calculate weekly changes
        for col in ["Confirmed", "Deaths", "Recovered"]:
            weekly[f"Weekly{col}"] = weekly[col].diff().fillna(0).astype(int)
        
        return weekly
    
    def aggregate_monthly(self, data: pd.DataFrame) -> pd.DataFrame:
        """Aggregate by month"""
        self._logger.info("Aggregating monthly statistics")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        # Ensure temporal columns exist
        if "Year" not in data.columns or "Month" not in data.columns:
            data = data.copy()
            data["Year"] = data["ObservationDate"].dt.year
            data["Month"] = data["ObservationDate"].dt.month
        
        monthly = data.groupby(["Year", "Month"]).agg({
            "Confirmed": "max",
            "Deaths": "max",
            "Recovered": "max",
            "Active": "max"
        }).reset_index()
        
        # Calculate monthly changes
        for col in ["Confirmed", "Deaths", "Recovered"]:
            monthly[f"Monthly{col}"] = monthly[col].diff().fillna(0).astype(int)
        
        return monthly
    
    def get_time_range(self, data: pd.DataFrame) -> Dict[str, datetime]:
        """Get date range of dataset"""
        return {
            "start_date": data["ObservationDate"].min(),
            "end_date": data["ObservationDate"].max(),
            "total_days": (data["ObservationDate"].max() - data["ObservationDate"].min()).days
        }
    
    def get_latest_day_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Get most recent day's data"""
        latest_date = data["ObservationDate"].max()
        return data[data["ObservationDate"] == latest_date]
    
    def get_date_range_data(
        self, 
        data: pd.DataFrame, 
        start_date: str, 
        end_date: str
    ) -> pd.DataFrame:
        """Filter data by date range"""
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        
        return data[
            (data["ObservationDate"] >= start) & 
            (data["ObservationDate"] <= end)
        ]