# File: src/domain/repositories.py

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Protocol
import pandas as pd
from matplotlib.figure import Figure


class DataReader(Protocol):
    
    def read(self, source: str) -> pd.DataFrame:
        ...


class DataWriter(Protocol):
    
    def write(self, data: pd.DataFrame, destination: str) -> Path:
        ...


class ImageWriter(Protocol):
    
    def write(self, figure: Figure, destination: str) -> Path:
        ...


class DataSourceRepository(ABC):
    
    @abstractmethod
    def load_raw_data(self, identifier: str) -> pd.DataFrame:
        pass
    
    @abstractmethod
    def load_processed_data(self, identifier: str) -> pd.DataFrame:
        pass


class DataPersistenceRepository(ABC):
    
    @abstractmethod
    def save_processed_data(self, data: pd.DataFrame, identifier: str) -> Path:
        pass
    
    @abstractmethod
    def save_report_image(self, figure: Figure, identifier: str) -> Path:
        pass