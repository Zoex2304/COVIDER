# File: src/domain/repositories.py

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Protocol
import pandas as pd
from matplotlib.figure import Figure


class DataReader(Protocol):
    """
    Protocol defining the contract for reading data.
    
    This is an interface (via Protocol) that any data reader must implement.
    It follows the Interface Segregation Principle - clients only depend
    on methods they actually use.
    """
    
    def read(self, source: str) -> pd.DataFrame:
        """Read data from a source and return as DataFrame."""
        ...


class DataWriter(Protocol):
    """
    Protocol for writing processed data.
    
    Segregated from DataReader to follow ISP.
    """
    
    def write(self, data: pd.DataFrame, destination: str) -> Path:
        """Write DataFrame to a destination."""
        ...


class ImageWriter(Protocol):
    """
    Protocol for writing image files.
    
    Separate responsibility from data writing.
    """
    
    def write(self, figure: Figure, destination: str) -> Path:
        """Write a matplotlib Figure to a file."""
        ...


class DataSourceRepository(ABC):
    """
    Abstract base class for data source operations.
    
    This defines the contract that all data repositories must follow.
    Follows Dependency Inversion Principle - high-level modules depend
    on this abstraction, not concrete implementations.
    """
    
    @abstractmethod
    def load_raw_data(self, identifier: str) -> pd.DataFrame:
        """Load raw data by identifier."""
        pass
    
    @abstractmethod
    def load_processed_data(self, identifier: str) -> pd.DataFrame:
        """Load processed data by identifier."""
        pass


class DataPersistenceRepository(ABC):
    """
    Abstract base class for data persistence operations.
    
    Separate from DataSource to follow Single Responsibility Principle.
    """
    
    @abstractmethod
    def save_processed_data(self, data: pd.DataFrame, identifier: str) -> Path:
        """Save processed data."""
        pass
    
    @abstractmethod
    def save_report_image(self, figure: Figure, identifier: str) -> Path:
        """Save report visualization."""
        pass