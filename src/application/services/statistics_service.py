# ===================================================================
# File: src/application/services/statistics_service.py
# ===================================================================

import logging
import pandas as pd
from typing import Dict
from src.domain.repositories import DataSourceRepository


class StatisticsService:
    """Service for statistical analysis"""
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repo = source_repository
        from src.application.aggregators.statistical_aggregator import StatisticalAggregator
        self._aggregator = StatisticalAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def get_global_metrics(self, data_id: str) -> Dict:
        """Get comprehensive global metrics"""
        self._logger.info("Calculating global metrics")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.calculate_global_metrics(data)
    
    def get_mortality_rates(self, data_id: str) -> pd.DataFrame:
        """Get mortality rates by country"""
        self._logger.info("Calculating mortality rates")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.calculate_mortality_rates(data)
    
    def get_recovery_rates(self, data_id: str) -> pd.DataFrame:
        """Get recovery rates by country"""
        self._logger.info("Calculating recovery rates")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.calculate_recovery_rates(data)
    
    def get_correlation_matrix(self, data_id: str) -> pd.DataFrame:
        """Get correlation matrix"""
        self._logger.info("Calculating correlation matrix")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.calculate_correlation_matrix(data)
    
    def get_distribution_stats(
        self, 
        data_id: str, 
        metric: str = "Confirmed"
    ) -> Dict:
        """Get distribution statistics"""
        self._logger.info(f"Calculating distribution for {metric}")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.calculate_distribution_stats(data, metric)
    
    def get_outliers(
        self, 
        data_id: str, 
        metric: str = "Confirmed"
    ) -> pd.DataFrame:
        """Identify outliers"""
        self._logger.info(f"Identifying outliers for {metric}")
        data = self._source_repo.load_processed_data(data_id)
        return self._aggregator.identify_outliers(data, metric)