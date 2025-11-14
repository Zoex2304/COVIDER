# File: src/infrastructure/di/container.py

from pathlib import Path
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


class DependencyContainer:
    """
    Dependency Injection Container (Simple Service Locator pattern).

    Single Responsibility: Construct and wire together all dependencies.

    This class knows about all concrete implementations and how to
    construct them, isolating this knowledge in one place.
    The rest of the application depends only on abstractions.
    """

    def __init__(self):
        self._instances = {}

    def get_data_processing_service(self) -> CovidDataProcessingService:
        """
        Factory method for DataProcessingService.

        Constructs the service with all its dependencies properly injected.
        Uses lazy initialization and caching.
        """
        key = "data_processing_service"

        if key not in self._instances:
            self._instances[key] = CovidDataProcessingService(
                source_repository=self.get_source_repository(),
                persistence_repository=self.get_persistence_repository(),
                transformer=self.get_transformer(),
            )

        return self._instances[key]

    def get_reporting_service(self) -> CovidReportingService:
        """Factory method for ReportingService."""
        key = "reporting_service"

        if key not in self._instances:
            self._instances[key] = CovidReportingService(
                source_repository=self.get_source_repository(),
                persistence_repository=self.get_persistence_repository(),
                aggregator=self.get_aggregator(),
                report_generator=self.get_report_generator(),
            )

        return self._instances[key]

    def get_source_repository(self) -> FileDataSourceRepository:
        """Factory method for source repository."""
        key = "source_repository"

        if key not in self._instances:
            self._instances[key] = FileDataSourceRepository(
                raw_reader=self._create_raw_reader(),
                processed_reader=self._create_processed_reader(),
            )

        return self._instances[key]

    def get_persistence_repository(self) -> FileDataPersistenceRepository:
        """Factory method for persistence repository."""
        key = "persistence_repository"

        if key not in self._instances:
            self._instances[key] = FileDataPersistenceRepository(
                data_writer=self._create_data_writer(),
                image_writer=self._create_image_writer(),
            )

        return self._instances[key]

    def get_transformer(self) -> CovidDataTransformer:
        """Factory method for data transformer."""
        key = "transformer"

        if key not in self._instances:
            self._instances[key] = CovidDataTransformer()

        return self._instances[key]

    def get_aggregator(self) -> GlobalCovidAggregator:
        """Factory method for data aggregator."""
        key = "aggregator"

        if key not in self._instances:
            self._instances[key] = GlobalCovidAggregator()

        return self._instances[key]

    def get_report_generator(self) -> GlobalSummaryReportGenerator:
        """Factory method for report generator."""
        key = "report_generator"

        if key not in self._instances:
            self._instances[key] = GlobalSummaryReportGenerator()

        return self._instances[key]

    # Private factory methods for lower-level components

    def _create_raw_reader(self) -> CsvDataReader:
        """Create reader for raw data."""
        return CsvDataReader(base_path=settings.RAW_DATA_DIR)

    def _create_processed_reader(self) -> CsvDataReader:
        """Create reader for processed data."""
        return CsvDataReader(base_path=settings.PROCESSED_DATA_DIR)

    def _create_data_writer(self) -> CsvDataWriter:
        """Create writer for processed data."""
        return CsvDataWriter(base_path=settings.PROCESSED_DATA_DIR)

    def _create_image_writer(self) -> PngImageWriter:
        """Create writer for report images."""
        return PngImageWriter(base_path=settings.REPORTS_DIR)


# Global container instance (singleton)
_container = None


def get_container() -> DependencyContainer:
    """
    Get the global dependency container instance.

    This provides a simple way to access the container from
    anywhere in the application.
    """
    global _container
    if _container is None:
        _container = DependencyContainer()
    return _container
