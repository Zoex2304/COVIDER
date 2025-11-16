# File: src/application/aggregators/geographical_aggregator.py
# (File dimodifikasi untuk integrasi data populasi)

import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from src.application.aggregators.data_validator import DataColumnValidator


class GeographicalAggregator:
    """
    Aggregate COVID data by geographical regions.
    
    This class maintains Single Responsibility by focusing on geographical
    aggregation operations. It uses composition with DataColumnValidator
    to ensure data integrity before performing aggregations.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._validator = DataColumnValidator()
    
    def aggregate_by_country(
        self, 
        data: pd.DataFrame, 
        population_data: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """Get latest statistics by country"""
        self._logger.info("Aggregating by country")
        
        # Ensure derived columns exist (defensive programming)
        data = self._validator.ensure_derived_columns(data)
        
        # Get latest date per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        country_stats = latest.groupby("Country/Region").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum",
            "CFR": "mean",
            "RecoveryRate": "mean",
            "ObservationDate": "max"
        }).reset_index()
        
        # Gabungkan dengan data populasi jika tersedia
        if population_data is not None and not population_data.empty:
            country_stats = pd.merge(
                country_stats, 
                population_data, 
                left_on="Country/Region", 
                right_on="country", 
                how="left"
            )
            # Hapus kolom 'country' yang duplikat setelah merge
            country_stats = country_stats.drop(columns=['country'], errors='ignore')
            
            # Ganti NaN/NaT (dari left merge) dengan None agar aman untuk JSON
            country_stats = country_stats.replace({np.nan: None, pd.NaT: None})

        # Sort by confirmed cases
        country_stats = country_stats.sort_values("Confirmed", ascending=False)
        
        return country_stats
    
    def get_top_countries(
        self, 
        data: pd.DataFrame, 
        population_data: Optional[pd.DataFrame] = None,
        metric: str = "Confirmed", 
        n: int = 20
    ) -> pd.DataFrame:
        """Get top N countries by specified metric"""
        self._logger.info(f"Getting top {n} countries by {metric}")
        
        # Teruskan population_data ke aggregate_by_country
        country_stats = self.aggregate_by_country(data, population_data)
        return country_stats.nlargest(n, metric)
    
    def aggregate_by_province(
        self, 
        data: pd.DataFrame, 
        country: str
    ) -> pd.DataFrame:
        """Get latest statistics by province for a specific country"""
        self._logger.info(f"Aggregating provinces for {country}")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        country_data = data[data["Country/Region"] == country]
        
        # Get latest date
        latest_date = country_data["ObservationDate"].max()
        latest = country_data[country_data["ObservationDate"] == latest_date]
        
        province_stats = latest.groupby("Province/State").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum",
            "CFR": "mean",
            "RecoveryRate": "mean"
        }).reset_index()
        
        province_stats = province_stats.sort_values("Confirmed", ascending=False)
        
        return province_stats
    
    def get_country_timeline(
        self, 
        data: pd.DataFrame, 
        country: str
    ) -> pd.DataFrame:
        """Get full timeline for a specific country"""
        self._logger.info(f"Getting timeline for {country}")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        country_data = data[data["Country/Region"] == country]
        
        timeline = country_data.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index()
        
        # Calculate daily changes
        for col in ["Confirmed", "Deaths", "Recovered"]:
            timeline[f"Daily{col}"] = timeline[col].diff().fillna(0).astype(int)
            timeline[f"Daily{col}"] = timeline[f"Daily{col}"].clip(lower=0)
        
        return timeline
    
    def compare_countries(
        self, 
        data: pd.DataFrame, 
        countries: List[str],
        population_data: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """Compare statistics across multiple countries"""
        self._logger.info(f"Comparing countries: {countries}")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        comparison_data = []
        
        for country in countries:
            country_data = data[data["Country/Region"] == country]
            
            if country_data.empty:
                self._logger.warning(f"No data for country: {country}")
                continue
            
            latest = country_data.sort_values("ObservationDate").tail(1)
            
            stats = {
                "Country": country,
                "Confirmed": int(latest["Confirmed"].sum()),
                "Deaths": int(latest["Deaths"].sum()),
                "Recovered": int(latest["Recovered"].sum()),
                "Active": int(latest["Active"].sum()),
                "CFR": float(latest["CFR"].mean()),
                "RecoveryRate": float(latest["RecoveryRate"].mean()),
                "Date": latest["ObservationDate"].max()
            }
            
            # Tambahkan data populasi ke dict stats
            if population_data is not None and not population_data.empty:
                pop_row = population_data[population_data['country'] == country]
                if not pop_row.empty:
                    stats["population_2024"] = int(pop_row["population_2024"].iloc[0]) if pop_row["population_2024"].iloc[0] is not None else None
                    stats["image_url"] = pop_row["image_url"].iloc[0]
                    stats["alpha2"] = pop_row["alpha2"].iloc[0]
                    stats["region"] = pop_row["region"].iloc[0]
                else:
                    # Pastikan kolom ada meskipun null
                    stats["population_2024"] = None
                    stats["image_url"] = None
                    stats["alpha2"] = None
                    stats["region"] = None
            
            comparison_data.append(stats)
            
        df = pd.DataFrame(comparison_data)
        # Ganti NaN/NaT dengan None
        df = df.replace({np.nan: None, pd.NaT: None})
        return df
    
    def get_countries_summary(self, data: pd.DataFrame) -> Dict:
        """Get summary statistics across all countries"""
        self._logger.info("Generating countries summary")
        
        # Ensure derived columns exist
        data = self._validator.ensure_derived_columns(data)
        
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        return {
            "total_countries": data["Country/Region"].nunique(),
            "countries_with_cases": len(latest[latest["Confirmed"] > 0]),
            "countries_with_deaths": len(latest[latest["Deaths"] > 0]),
            "countries_with_recoveries": len(latest[latest["Recovered"] > 0]),
            "avg_cfr": float(latest["CFR"].mean()),
            "avg_recovery_rate": float(latest["RecoveryRate"].mean())
        }