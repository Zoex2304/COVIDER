# File: src/domain/services.py

from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd
from matplotlib.figure import Figure
from .models import GlobalSummary


class DataTransformer(ABC):
    @abstractmethod
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        pass


class DataAggregator(ABC):
    @abstractmethod
    def aggregate_global(self, data: pd.DataFrame) -> GlobalSummary:
        pass


class ReportGenerator(ABC):
    @abstractmethod
    def generate(self, summary: GlobalSummary) -> Figure:
        pass


class DataProcessingService(ABC):
    @abstractmethod
    def process_raw_data(self, source_id: str, target_id: str) -> Path:
        pass


class ReportingService(ABC):
    @abstractmethod
    def generate_global_report(self, data_id: str, report_id: str) -> Path:
        pass
