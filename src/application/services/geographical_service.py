# ===================================================================
# File: src/application/services/geographical_service.py
# FIXED: Safe date conversion in get_country_details
# ===================================================================

import logging
import pandas as pd
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.geographical_aggregator import GeographicalAggregator


class GeographicalService:
    """Service for geographical data analysis."""
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repository = source_repository
        self._aggregator = GeographicalAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def get_countries_summary(self, data_id: str) -> pd.DataFrame:
        """Get summary for all countries."""
        self._logger.info("Getting countries summary")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.aggregate_by_country(data)
    
    def get_top_countries(
        self,
        data_id: str,
        metric: str = "Confirmed",
        n: int = 20
    ) -> pd.DataFrame:
        """Get top N countries by specified metric."""
        self._logger.info(f"Getting top {n} countries by {metric}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.get_top_countries(data, metric, n)
    
    def get_country_details(self, data_id: str, country_name: str) -> dict:
        """Get detailed statistics for a specific country."""
        self._logger.info(f"Getting details for {country_name}")
        data = self._source_repository.load_processed_data(data_id)
        
        country_data = data[data["Country/Region"] == country_name]
        
        if country_data.empty:
            raise ValueError(f"No data found for country: {country_name}")
        
        latest = country_data.sort_values("ObservationDate", ascending=False).head(1)
        
        # FIXED: Safe date conversion
        last_updated = latest["ObservationDate"].iloc[0]
        if isinstance(last_updated, str):
            last_updated_str = last_updated
        elif hasattr(last_updated, 'strftime'):
            last_updated_str = last_updated.strftime("%Y-%m-%d")
        else:
            last_updated_str = pd.Timestamp(last_updated).strftime("%Y-%m-%d")
        
        return {
            "country": country_name,
            "confirmed": int(latest["Confirmed"].iloc[0]),
            "deaths": int(latest["Deaths"].iloc[0]),
            "recovered": int(latest["Recovered"].iloc[0]),
            "active": int(latest["Active"].iloc[0]),
            "last_updated": last_updated_str
        }
    
    def get_provinces(self, data_id: str, country_name: str) -> pd.DataFrame:
        """Get province breakdown for a country."""
        self._logger.info(f"Getting provinces for {country_name}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.aggregate_by_province(data, country_name)
    
    def compare_countries(
        self,
        data_id: str,
        countries: list
    ) -> pd.DataFrame:
        """Compare statistics across multiple countries."""
        self._logger.info(f"Comparing countries: {countries}")
        data = self._source_repository.load_processed_data(data_id)
        return self._aggregator.compare_countries(data, countries)