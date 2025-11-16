# ===================================================================
# File: src/infrastructure/di/container.py
# (File dimodifikasi untuk mendaftarkan PopulationService dan TableService)
# ===================================================================

from pathlib import Path
from application.services.advanced_analytics_service import AdvancedAnalyticsService
from src.config import settings
from src.infrastructure.io.csv_io import CsvDataReader, CsvDataWriter
from src.infrastructure.io.image_io import PngImageWriter
from src.infrastructure.repositories.file_repository import (
    FileDataSourceRepository,
    FileDataPersistenceRepository,
)
from src.application.transformers.covid_data_transformer import CovidDataTransformer
from src.application.aggregators.global_aggregator import GlobalCovidAggregator
from src.application.reports.global_report_generator import GlobalSummaryReportGenerator
from src.application.services.data_processing_service import CovidDataProcessingService
from src.application.services.reporting_service import CovidReportingService
from src.application.services.prediction_service import PredictionService
from src.application.services.time_series_service import TimeSeriesService
from src.application.services.geographical_service import GeographicalService
from src.application.services.statistics_service import StatisticsService
from src.application.services.visualization_service import VisualizationService
# Impor service baru
from src.application.services.population_service import PopulationService
from src.application.services.table_service import TableService


class DependencyContainer:
    def __init__(self):
        self._instances = {}
        self._advanced_analytics_service = None

    def get_data_processing_service(self) -> CovidDataProcessingService:
        key = "data_processing_service"

        if key not in self._instances:
            self._instances[key] = CovidDataProcessingService(
                source_repository=self.get_source_repository(),
                persistence_repository=self.get_persistence_repository(),
                transformer=self.get_transformer(),
            )

        return self._instances[key]

    def get_reporting_service(self) -> CovidReportingService:
        key = "reporting_service"

        if key not in self._instances:
            self._instances[key] = CovidReportingService(
                source_repository=self.get_source_repository(),
                persistence_repository=self.get_persistence_repository(),
                aggregator=self.get_aggregator(),
                report_generator=self.get_report_generator(),
            )

        return self._instances[key]
    
    def get_advanced_analytics_service(self) -> 'AdvancedAnalyticsService':
        """Get or create AdvancedAnalyticsService singleton."""
        if self._advanced_analytics_service is None:
            from src.application.services.advanced_analytics_service import AdvancedAnalyticsService
            self._advanced_analytics_service = AdvancedAnalyticsService(
                self.get_source_repository()
            )
        return self._advanced_analytics_service

    def get_prediction_service(self) -> PredictionService:
        key = "prediction_service"
        
        if key not in self._instances:
            self._instances[key] = PredictionService(
                source_repository=self.get_source_repository()
            )
            
        return self._instances[key]

    def get_time_series_service(self) -> TimeSeriesService:
        key = "time_series_service"
        
        if key not in self._instances:
            self._instances[key] = TimeSeriesService(
                self.get_source_repository()
            )
        return self._instances[key]

    def get_geographical_service(self) -> GeographicalService:
        key = "geographical_service"
        
        if key not in self._instances:
            self._instances[key] = GeographicalService(
                self.get_source_repository()
            )
        return self._instances[key]

    def get_statistics_service(self) -> StatisticsService:
        key = "statistics_service"
        
        if key not in self._instances:
            self._instances[key] = StatisticsService(
                self.get_source_repository()
            )
        return self._instances[key]

    def get_visualization_service(self) -> VisualizationService:
        key = "visualization_service"
        
        if key not in self._instances:
            self._instances[key] = VisualizationService(
                self.get_source_repository(),
                self.get_persistence_repository()
            )
        return self._instances[key]

    # ===================================================================
    # PENAMBAHAN SERVICE BARU
    # ===================================================================
    def get_population_service(self) -> PopulationService:
        key = "population_service"
        
        if key not in self._instances:
            self._instances[key] = PopulationService(
                source_repository=self.get_source_repository()
            )
        return self._instances[key]

    def get_table_service(self) -> TableService:
        key = "table_service"
        
        if key not in self._instances:
            self._instances[key] = TableService(
                source_repository=self.get_source_repository()
            )
        return self._instances[key]
    # ===================================================================

    def get_source_repository(self) -> FileDataSourceRepository:
        key = "source_repository"

        if key not in self._instances:
            self._instances[key] = FileDataSourceRepository(
                raw_reader=self._create_raw_reader(),
                processed_reader=self._create_processed_reader(),
            )

        return self._instances[key]

    def get_persistence_repository(self) -> FileDataPersistenceRepository:
        key = "persistence_repository"

        if key not in self._instances:
            self._instances[key] = FileDataPersistenceRepository(
                data_writer=self._create_data_writer(),
                image_writer=self._create_image_writer(),
            )

        return self._instances[key]

    def get_transformer(self) -> CovidDataTransformer:
        key = "transformer"

        if key not in self._instances:
            self._instances[key] = CovidDataTransformer()

        return self._instances[key]

    def get_aggregator(self) -> GlobalCovidAggregator:
        key = "aggregator"

        if key not in self._instances:
            self._instances[key] = GlobalCovidAggregator()

        return self._instances[key]

    def get_report_generator(self) -> GlobalSummaryReportGenerator:
        key = "report_generator"

        if key not in self._instances:
            self._instances[key] = GlobalSummaryReportGenerator()

        return self._instances[key]

    # Private factory methods for lower-level components
    def _create_raw_reader(self) -> CsvDataReader:
        return CsvDataReader(base_path=settings.RAW_DATA_DIR)

    def _create_processed_reader(self) -> CsvDataReader:
        return CsvDataReader(base_path=settings.PROCESSED_DATA_DIR)

    def _create_data_writer(self) -> CsvDataWriter:
        return CsvDataWriter(base_path=settings.PROCESSED_DATA_DIR)

    def _create_image_writer(self) -> PngImageWriter:
        return PngImageWriter(base_path=settings.REPORTS_DIR)


# Global container instance (singleton)
_container = None


def get_container() -> DependencyContainer:
    global _container
    if _container is None:
        _container = DependencyContainer()
    return _container