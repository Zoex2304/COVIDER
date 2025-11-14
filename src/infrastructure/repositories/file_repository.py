# File: src/infrastructure/repositories/file_repository.py

import logging
from pathlib import Path
import pandas as pd
from matplotlib.figure import Figure
from src.domain.repositories import DataSourceRepository, DataPersistenceRepository


class FileDataSourceRepository(DataSourceRepository):
    """
    Concrete repository for file-based data sources.
    
    Single Responsibility: Coordinate reading of data from files.
    Delegates actual I/O to reader objects (composition over inheritance).
    """
    
    def __init__(self, raw_reader, processed_reader):
        """
        Args:
            raw_reader: Object implementing DataReader protocol for raw data
            processed_reader: Object implementing DataReader protocol for processed data
        """
        self._raw_reader = raw_reader
        self._processed_reader = processed_reader
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def load_raw_data(self, identifier: str) -> pd.DataFrame:
        """Load raw data using the raw data reader."""
        self._logger.info(f"Loading raw data: {identifier}")
        return self._raw_reader.read(identifier)
    
    def load_processed_data(self, identifier: str) -> pd.DataFrame:
        """Load processed data using the processed data reader."""
        self._logger.info(f"Loading processed data: {identifier}")
        return self._processed_reader.read(identifier)


class FileDataPersistenceRepository(DataPersistenceRepository):
    """
    Concrete repository for file-based data persistence.
    
    Single Responsibility: Coordinate writing of data to files.
    Delegates actual I/O to writer objects.
    """
    
    def __init__(self, data_writer, image_writer):
        """
        Args:
            data_writer: Object implementing DataWriter protocol
            image_writer: Object implementing ImageWriter protocol
        """
        self._data_writer = data_writer
        self._image_writer = image_writer
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def save_processed_data(self, data: pd.DataFrame, identifier: str) -> Path:
        """Save processed data using the data writer."""
        self._logger.info(f"Saving processed data: {identifier}")
        return self._data_writer.write(data, identifier)
    
    def save_report_image(self, figure: Figure, identifier: str) -> Path:
        """Save report image using the image writer."""
        self._logger.info(f"Saving report image: {identifier}")
        return self._image_writer.write(figure, identifier)