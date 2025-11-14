# File: src/infrastructure/repositories/file_repository.py

import logging
from pathlib import Path
import pandas as pd
from matplotlib.figure import Figure
from src.domain.repositories import DataSourceRepository, DataPersistenceRepository


class FileDataSourceRepository(DataSourceRepository):
    
    def __init__(self, raw_reader, processed_reader):
        self._raw_reader = raw_reader
        self._processed_reader = processed_reader
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def load_raw_data(self, identifier: str) -> pd.DataFrame:
        self._logger.info(f"Loading raw data: {identifier}")
        return self._raw_reader.read(identifier)
    
    def load_processed_data(self, identifier: str) -> pd.DataFrame:
        self._logger.info(f"Loading processed data: {identifier}")
        return self._processed_reader.read(identifier)


class FileDataPersistenceRepository(DataPersistenceRepository):
    
    def __init__(self, data_writer, image_writer):
        self._data_writer = data_writer
        self._image_writer = image_writer
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def save_processed_data(self, data: pd.DataFrame, identifier: str) -> Path:
        self._logger.info(f"Saving processed data: {identifier}")
        return self._data_writer.write(data, identifier)
    
    def save_report_image(self, figure: Figure, identifier: str) -> Path:
        self._logger.info(f"Saving report image: {identifier}")
        return self._image_writer.write(figure, identifier)