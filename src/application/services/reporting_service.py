# File: src/application/services/reporting_service.py

import logging
from pathlib import Path
import pandas as pd
from src.domain.services import ReportingService, DataAggregator, ReportGenerator
from src.domain.repositories import DataSourceRepository, DataPersistenceRepository


class CovidReportingService(ReportingService):
    """
    Concrete implementation of ReportingService.
    
    Single Responsibility: Orchestrate the report generation workflow.
    
    Like the data processing service, this is an orchestrator that
    delegates work to specialized collaborators.
    """
    
    def __init__(
        self,
        source_repository: DataSourceRepository,
        persistence_repository: DataPersistenceRepository,
        aggregator: DataAggregator,
        report_generator: ReportGenerator
    ):
        """
        Constructor injection of dependencies (abstractions).
        
        Follows Dependency Inversion Principle.
        """
        self._source_repo = source_repository
        self._persistence_repo = persistence_repository
        self._aggregator = aggregator
        self._report_generator = report_generator
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def generate_global_report(self, data_id: str, report_id: str) -> Path:
        """
        Orchestrate the report generation workflow.
        
        Steps:
        1. Load processed data (via repository)
        2. Parse dates (application logic)
        3. Aggregate data (via aggregator)
        4. Generate visualization (via report generator)
        5. Save report (via repository)
        
        Only orchestration - actual work delegated to collaborators.
        """
        self._logger.info(f"Starting report generation: {data_id} -> {report_id}")
        
        # Step 1: Load
        data = self._source_repo.load_processed_data(data_id)
        self._validate_data_loaded(data)
        
        # Step 2: Parse dates (application-level concern)
        data = self._ensure_dates_parsed(data)
        
        # Step 3: Aggregate
        summary = self._aggregator.aggregate_global(data)
        
        # Step 4: Generate visualization
        figure = self._report_generator.generate(summary)
        
        # Step 5: Save
        output_path = self._persistence_repo.save_report_image(
            figure,
            report_id
        )
        
        self._logger.info(f"Report generation complete. Output: {output_path}")
        return output_path
    
    def _validate_data_loaded(self, data: pd.DataFrame) -> None:
        """Validate that data was successfully loaded."""
        if data.empty:
            error_msg = "Processed data is empty"
            self._logger.error(error_msg)
            raise ValueError(error_msg)
    
    def _ensure_dates_parsed(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure date columns are properly parsed.
        
        This is application-level logic (not domain logic) because
        it's handling the technical concern of date parsing which
        may have been lost during CSV serialization.
        """
        date_columns = ["ObservationDate", "Last Update"]
        
        for col in date_columns:
            if col in data.columns and not pd.api.types.is_datetime64_any_dtype(data[col]):
                data[col] = pd.to_datetime(data[col], errors="coerce")
                self._logger.debug(f"Parsed '{col}' to datetime")
        
        return data