# File: src/application/services/data_processing_service.py

import logging
from pathlib import Path
from src.domain.services import DataProcessingService, DataTransformer
from src.domain.repositories import DataSourceRepository, DataPersistenceRepository


class CovidDataProcessingService(DataProcessingService):
    
    def __init__(
        self,
        source_repository: DataSourceRepository,
        persistence_repository: DataPersistenceRepository,
        transformer: DataTransformer
    ):
        self._source_repo = source_repository
        self._persistence_repo = persistence_repository
        self._transformer = transformer
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def process_raw_data(self, source_id: str, target_id: str) -> Path:
        self._logger.info(f"Starting processing pipeline: {source_id} -> {target_id}")
        
        # Step 1: Load
        raw_data = self._source_repo.load_raw_data(source_id)
        self._validate_data_loaded(raw_data, "raw")
        
        # Step 2: Transform
        processed_data = self._transformer.transform(raw_data)
        self._validate_data_loaded(processed_data, "processed")
        
        # Step 3: Save
        output_path = self._persistence_repo.save_processed_data(
            processed_data,
            target_id
        )
        
        self._logger.info(f"Processing complete. Output: {output_path}")
        return output_path
    
    def _validate_data_loaded(self, data, data_type: str) -> None:
        if data.empty:
            error_msg = f"{data_type} data is empty"
            self._logger.error(error_msg)
            raise ValueError(error_msg)