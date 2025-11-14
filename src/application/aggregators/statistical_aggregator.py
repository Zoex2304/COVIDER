# File: src/application/aggregators/statistical_aggregator.py

import logging
import pandas as pd
import numpy as np
from typing import Dict, List
from src.application.aggregators.data_validator import DataColumnValidator


class StatisticalAggregator:
    """
    Calculate statistical metrics and correlations.
    
    This class adheres to Single Responsibility by focusing exclusively on
    statistical calculations. It leverages DataColumnValidator to ensure
    data completeness, maintaining loose coupling and high cohesion.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._validator = DataColumnValidator()
    
    def calculate_global_metrics(self, data: pd.DataFrame) -> Dict:
        """Calculate comprehensive global statistics"""
        self._logger.info("Calculating global metrics")
        
        # Ensure derived columns exist (defensive programming)
        data = self._validator.ensure_derived_columns(data)
        
        # Get latest data
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        total_confirmed = int(latest["Confirmed"].sum())
        total_deaths = int(latest["Deaths"].sum())
        total_recovered = int(latest["Recovered"].sum())
        total_active = int(latest["Active"].sum())
        
        # FIX: Handle both datetime objects and strings
        max_date = latest["ObservationDate"].max()
        if isinstance(max_date, str):
            as_of_date = max_date
        elif hasattr(max_date, 'strftime'):
            as_of_date = max_date.strftime("%Y-%m-%d")
        else:
            as_of_date = str(max_date)
        
        return {
            "total_confirmed": total_confirmed,
            "total_deaths": total_deaths,
            "total_recovered": total_recovered,
            "total_active": total_active,
            "global_cfr": round((total_deaths / total_confirmed * 100) if total_confirmed > 0 else 0, 2),
            "global_recovery_rate": round((total_recovered / total_confirmed * 100) if total_confirmed > 0 else 0, 2),
            "global_active_rate": round((total_active / total_confirmed * 100) if total_confirmed > 0 else 0, 2),
            "as_of_date": as_of_date
        }
    
    def calculate_mortality_rates(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate mortality rates by country"""
        self._logger.info("Calculating mortality rates")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        mortality = latest.groupby("Country/Region").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "CFR": "mean"
        }).reset_index()
        
        mortality = mortality[mortality["Confirmed"] >= 100]  # Filter countries with < 100 cases
        mortality = mortality.sort_values("CFR", ascending=False)
        
        return mortality
    
    def calculate_recovery_rates(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate recovery rates by country"""
        self._logger.info("Calculating recovery rates")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        recovery = latest.groupby("Country/Region").agg({
            "Confirmed": "sum",
            "Recovered": "sum",
            "RecoveryRate": "mean"
        }).reset_index()
        
        recovery = recovery[recovery["Confirmed"] >= 100]
        recovery = recovery.sort_values("RecoveryRate", ascending=False)
        
        return recovery
    
    def calculate_correlation_matrix(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate correlation between metrics"""
        self._logger.info("Calculating correlation matrix")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        # Use latest data per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        metrics = ["Confirmed", "Deaths", "Recovered", "Active", "CFR", "RecoveryRate"]
        available_metrics = [m for m in metrics if m in latest.columns]
        
        correlation = latest[available_metrics].corr().round(3)
        
        return correlation
    
    def calculate_distribution_stats(
        self, 
        data: pd.DataFrame, 
        metric: str = "Confirmed"
    ) -> Dict:
        """Calculate distribution statistics for a metric"""
        self._logger.info(f"Calculating distribution stats for {metric}")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        values = latest.groupby("Country/Region")[metric].sum()
        
        return {
            "metric": metric,
            "mean": float(values.mean()),
            "median": float(values.median()),
            "std": float(values.std()),
            "min": float(values.min()),
            "max": float(values.max()),
            "q25": float(values.quantile(0.25)),
            "q75": float(values.quantile(0.75)),
            "total": float(values.sum())
        }
    
    def identify_outliers(
        self, 
        data: pd.DataFrame, 
        metric: str = "Confirmed",
        threshold: float = 2.0  # Changed from 3.0 to 2.0 for more sensitivity
    ) -> pd.DataFrame:
        """
        Identify statistical outliers using z-score.
        
        Note: Changed default threshold from 3.0 to 2.0 to detect outliers
        more effectively in datasets with high variance.
        """
        self._logger.info(f"Identifying outliers for {metric}")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        country_values = latest.groupby("Country/Region")[metric].sum().reset_index()
        
        # Calculate z-score only if we have enough data points and variance
        if len(country_values) < 3:
            self._logger.warning(f"Not enough data points for outlier detection: {len(country_values)}")
            return pd.DataFrame(columns=["Country/Region", metric, "ZScore", "IsOutlier"])
        
        mean = country_values[metric].mean()
        std = country_values[metric].std()
        
        # If standard deviation is zero or very small, no outliers exist
        if std < 0.01:
            self._logger.warning("Standard deviation too small for outlier detection")
            return pd.DataFrame(columns=["Country/Region", metric, "ZScore", "IsOutlier"])
        
        country_values["ZScore"] = (country_values[metric] - mean) / std
        country_values["IsOutlier"] = country_values["ZScore"].abs() > threshold
        
        outliers = country_values[country_values["IsOutlier"]].sort_values(
            metric, ascending=False
        )
        
        return outliers
    
    def calculate_growth_statistics(self, data: pd.DataFrame) -> Dict:
        """Calculate growth rate statistics"""
        self._logger.info("Calculating growth statistics")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        # Get data with growth rates
        if "ConfirmedGrowthRate" not in data.columns:
            self._logger.warning("Growth rates not calculated")
            return {}
        
        # Get last 7 days of data
        latest_date = data["ObservationDate"].max()
        week_ago = latest_date - pd.Timedelta(days=7)
        recent = data[data["ObservationDate"] > week_ago]
        
        # Calculate average growth by country
        country_growth = recent.groupby("Country/Region")["ConfirmedGrowthRate"].mean()
        
        return {
            "avg_global_growth_rate": float(country_growth.mean()),
            "median_growth_rate": float(country_growth.median()),
            "max_growth_rate": float(country_growth.max()),
            "min_growth_rate": float(country_growth.min()),
            "countries_with_positive_growth": int((country_growth > 0).sum()),
            "countries_with_negative_growth": int((country_growth < 0).sum())
        }
    
    def calculate_case_progression(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate how cases progress from active to resolved"""
        self._logger.info("Calculating case progression")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        daily = data.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Active": "sum",
            "Recovered": "sum",
            "Deaths": "sum"
        }).reset_index()
        
        # Calculate resolved cases
        daily["Resolved"] = daily["Recovered"] + daily["Deaths"]
        daily["ResolvedRate"] = (daily["Resolved"] / daily["Confirmed"] * 100).round(2)
        
        return daily