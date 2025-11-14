# File: src/domain/services.py

from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd
from matplotlib.figure import Figure
from .models import GlobalSummary


class DataTransformer(ABC):
    """
    Abstract base for data transformation operations.

    Defines the contract for any data transformation logic.
    Single Responsibility: Transform data from one form to another.
    """

    @abstractmethod
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """Transform raw data into cleaned data."""
        pass


class DataAggregator(ABC):
    """
    Abstract base for data aggregation operations.

    Single Responsibility: Aggregate data into summaries.
    """

    @abstractmethod
    def aggregate_global(self, data: pd.DataFrame) -> GlobalSummary:
        """Aggregate data into global summary."""
        pass


class ReportGenerator(ABC):
    """
    Abstract base for report generation.

    Single Responsibility: Generate visual reports.
    """

    @abstractmethod
    def generate(self, summary: GlobalSummary) -> Figure:
        """Generate a visual report from summary data."""
        pass


class DataProcessingService(ABC):
    """
    High-level service interface for data processing workflows.

    This orchestrates the overall business process but delegates
    actual work to specialized collaborators.
    """

    @abstractmethod
    def process_raw_data(self, source_id: str, target_id: str) -> Path:
        """
        Process raw data and save the result.

        Returns the path to the saved processed data.
        """
        pass


class ReportingService(ABC):
    """
    High-level service interface for reporting workflows.

    Orchestrates report generation but delegates work to specialists.
    """

    @abstractmethod
    def generate_global_report(self, data_id: str, report_id: str) -> Path:
        """
        Generate a global report and save it.

        Returns the path to the saved report image.
        """
        pass
