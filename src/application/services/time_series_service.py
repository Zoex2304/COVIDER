# ===================================================================
# File: src/application/services/time_series_service.py
# ===================================================================

import logging
import pandas as pd
from typing import Dict
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.temporal_aggregator import TemporalAggregator
from src.application.transformers.covid_data_transformer import TimeSeriesTransformer


class TimeSeriesService:
    """Service for time series analysis"""
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repo = source_repository
        self._aggregator = TemporalAggregator()
        self._transformer = TimeSeriesTransformer()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def get_global_timeline(self, data_id: str) -> pd.DataFrame:
        """Get global timeline data"""
        self._logger.info("Getting global timeline")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.aggregate_daily_global(data)
    
    def get_country_timeline(self, data_id: str, country: str) -> pd.DataFrame:
        """Get timeline for specific country"""
        self._logger.info(f"Getting timeline for {country}")
        data = self._source_repo.load_processed_data(data_id)
        
        from src.application.aggregators.geographical_aggregator import GeographicalAggregator
        geo_agg = GeographicalAggregator()
        return geo_agg.get_country_timeline(data, country)
    
    def get_daily_statistics(self, data_id: str) -> pd.DataFrame:
        """Get daily statistics"""
        self._logger.info("Getting daily statistics")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.aggregate_daily_global(data)
    
    def get_time_range(self, data_id: str) -> Dict:
        """Get date range of dataset"""
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.get_time_range(data)