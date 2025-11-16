# ===================================================================
# File: src/application/services/population_service.py
# (File baru untuk fitur populasi)
# ===================================================================

import logging
import pandas as pd
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.population_aggregator import PopulationAggregator

class PopulationService:
    """
    Service untuk logika bisnis terkait data populasi.
    
    Mengorkestrasi pengambilan data dari repositori dan 
    transformasi data menggunakan aggregator.
    """
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repository = source_repository
        self._aggregator = PopulationAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)

    def get_all_population_data(self, data_id: str) -> pd.DataFrame:
        """
        Mendapatkan data populasi yang sudah dibersihkan dan diagregasi.
        
        Args:
            data_id: Nama file CSV (e.g., 'world_population_merged.csv')
            
        Returns:
            DataFrame pandas yang berisi data populasi bersih.
        """
        self._logger.info(f"Loading population data: {data_id}")
        
        # 1. Muat data dari repositori
        data = self._source_repository.load_processed_data(data_id)
        
        if data.empty:
            self._logger.warning(f"No data found for {data_id}")
            return pd.DataFrame()
            
        # 2. Proses data menggunakan aggregator
        processed_data = self._aggregator.aggregate_population_data(data)
        
        return processed_data