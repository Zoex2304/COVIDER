# File: src/application/services/data_processing_service.py

import logging
from pathlib import Path
import pandas as pd
from src.domain.services import DataProcessingService
from src.domain.repositories import DataSourceRepository, DataPersistenceRepository
from src.application.transformers.covid_data_transformer import (
    CovidDataTransformer, 
    TimeSeriesTransformer
)


class CovidDataProcessingService(DataProcessingService):
    """Enhanced service with time series processing"""
    
    def __init__(
        self,
        source_repository: DataSourceRepository,
        persistence_repository: DataPersistenceRepository,
        transformer: CovidDataTransformer
    ):
        self._source_repo = source_repository
        self._persistence_repo = persistence_repository
        self._transformer = transformer
        self._ts_transformer = TimeSeriesTransformer()
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def process_raw_data(self, source_id: str, target_id: str) -> Path:
        """Process raw data with basic transformations"""
        self._logger.info(f"Starting data processing: {source_id} -> {target_id}")
        
        # Step 1: Load
        raw_data = self._source_repo.load_raw_data(source_id)
        self._validate_raw_data(raw_data)
        
        # Step 2: Transform
        processed_data = self._transformer.transform(raw_data)
        self._validate_processed_data(processed_data)
        
        # Step 3: Save
        output_path = self._persistence_repo.save_processed_data(
            processed_data,
            target_id
        )
        
        self._logger.info(f"Processing complete. Output: {output_path}")
        return output_path
    
    def process_with_time_series(
        self, 
        source_id: str, 
        target_id: str
    ) -> Path:
        """Process data with time series enhancements"""
        self._logger.info(f"Processing with time series: {source_id} -> {target_id}")
        
        # Step 1: Basic processing
        raw_data = self._source_repo.load_raw_data(source_id)
        self._validate_raw_data(raw_data)
        
        processed_data = self._transformer.transform(raw_data)
        self._validate_processed_data(processed_data)
        
        # Step 2: Add time series metrics
        processed_data = self._ts_transformer.add_daily_changes(processed_data)
        processed_data = self._ts_transformer.add_moving_averages(processed_data)
        processed_data = self._ts_transformer.add_growth_rates(processed_data)
        processed_data = self._ts_transformer.add_doubling_time(processed_data)
        
        # Step 3: Save
        output_path = self._persistence_repo.save_processed_data(
            processed_data,
            target_id
        )
        
        self._logger.info(f"Time series processing complete. Output: {output_path}")
        return output_path
    
    def _validate_raw_data(self, data: pd.DataFrame) -> None:
        if data.empty:
            error_msg = "Raw data is empty"
            self._logger.error(error_msg)
            raise ValueError(error_msg)
        
        required_cols = ["ObservationDate", "Country/Region", "Confirmed"]
        missing_cols = [col for col in required_cols if col not in data.columns]
        
        if missing_cols:
            error_msg = f"Missing required columns: {missing_cols}"
            self._logger.error(error_msg)
            raise ValueError(error_msg)
    
    def _validate_processed_data(self, data: pd.DataFrame) -> None:
        if data.empty:
            error_msg = "Processed data is empty after transformation"
            self._logger.error(error_msg)
            raise ValueError(error_msg)