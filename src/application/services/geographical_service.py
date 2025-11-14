# ===================================================================
# File: src/application/services/geographical_service.py
# ===================================================================

import logging
import pandas as pd
from typing import Dict, List
from src.domain.repositories import DataSourceRepository


class GeographicalService:
    """Service for geographical analysis"""
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repo = source_repository
        from src.application.aggregators.geographical_aggregator import GeographicalAggregator
        self._aggregator = GeographicalAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def get_countries_summary(self, data_id: str) -> pd.DataFrame:
        """Get summary for all countries"""
        self._logger.info("Getting countries summary")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.aggregate_by_country(data)
    
    def get_top_countries(
        self, 
        data_id: str, 
        metric: str = "Confirmed", 
        n: int = 20
    ) -> pd.DataFrame:
        """Get top N countries"""
        self._logger.info(f"Getting top {n} countries by {metric}")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.get_top_countries(data, metric, n)
    
    def get_country_details(self, data_id: str, country: str) -> Dict:
        """Get detailed statistics for a country"""
        self._logger.info(f"Getting details for {country}")
        data = self._source_repo.load_processed_data(data_id)
        
        country_data = data[data["Country/Region"] == country]
        
        if country_data.empty:
            raise ValueError(f"No data found for country: {country}")
        
        latest = country_data.sort_values("ObservationDate").tail(1)
        
        return {
            "country": country,
            "confirmed": int(latest["Confirmed"].sum()),
            "deaths": int(latest["Deaths"].sum()),
            "recovered": int(latest["Recovered"].sum()),
            "active": int(latest["Active"].sum()),
            "cfr": float(latest["CFR"].mean()),
            "recovery_rate": float(latest["RecoveryRate"].mean()),
            "last_updated": latest["ObservationDate"].max().strftime("%Y-%m-%d")
        }
    
    def get_provinces(self, data_id: str, country: str) -> pd.DataFrame:
        """Get province breakdown for a country"""
        self._logger.info(f"Getting provinces for {country}")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.aggregate_by_province(data, country)
    
    def compare_countries(
        self, 
        data_id: str, 
        countries: List[str]
    ) -> pd.DataFrame:
        """Compare multiple countries"""
        self._logger.info(f"Comparing countries: {countries}")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.compare_countries(data, countries)