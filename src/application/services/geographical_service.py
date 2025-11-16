# ===================================================================
# File: src/application/services/geographical_service.py
# FIXED: Safe date conversion in get_country_details + Population data integration
# ===================================================================

import logging
import pandas as pd
import numpy as np
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.geographical_aggregator import GeographicalAggregator
# Impor aggregator populasi
from src.application.aggregators.population_aggregator import PopulationAggregator
from typing import Optional


class GeographicalService:
    """Service for geographical data analysis."""
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repository = source_repository
        self._aggregator = GeographicalAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)
        
        # Inisialisasi aggregator dan cache untuk data populasi
        self._population_aggregator = PopulationAggregator()
        self._population_data: Optional[pd.DataFrame] = None
    
    def _load_population_data(self) -> pd.DataFrame:
        """
        Memuat dan memproses data populasi, menggunakan cache internal.
        Ini memastikan data populasi hanya dimuat dan diproses sekali.
        """
        if self._population_data is None:
            self._logger.info("Loading and caching population data for merge")
            try:
                pop_raw_data = self._source_repository.load_processed_data("world_population_merged.csv")
                if pop_raw_data.empty:
                    self._logger.warning("Population data file is empty, returning empty DataFrame.")
                    self._population_data = pd.DataFrame()
                else:
                    self._population_data = self._population_aggregator.aggregate_population_data(pop_raw_data)

                    # ==================================================
                    # PERBAIKAN: Menyamakan nama negara
                    # ==================================================
                    self._logger.info("Applying country name patches for merge consistency...")
                    country_name_map = {
                        "United States": "US"
                        # "Nama di CSV Populasi": "Nama di CSV COVID"
                    }
                    # Ganti nama di kolom 'country'
                    self._population_data['country'] = self._population_data['country'].replace(country_name_map)
                    self._logger.info("Country name patching complete.")
                    # ==================================================
            except FileNotFoundError:
                self._logger.error("world_population_merged.csv not found. Population data will be missing.")
                self._population_data = pd.DataFrame()
        
        return self._population_data

    def get_countries_summary(self, data_id: str) -> pd.DataFrame:
        """Get summary for all countries."""
        self._logger.info("Getting countries summary")
        data = self._source_repository.load_processed_data(data_id)
        # Muat data populasi dan teruskan ke aggregator
        pop_data = self._load_population_data()
        return self._aggregator.aggregate_by_country(data, pop_data)
    
    def get_top_countries(
        self,
        data_id: str,
        metric: str = "Confirmed",
        n: int = 20
    ) -> pd.DataFrame:
        """Get top N countries by specified metric."""
        self._logger.info(f"Getting top {n} countries by {metric}")
        data = self._source_repository.load_processed_data(data_id)
        # Muat data populasi dan teruskan ke aggregator
        pop_data = self._load_population_data()
        return self._aggregator.get_top_countries(data, pop_data, metric, n)
    
    def get_country_details(self, data_id: str, country_name: str) -> dict:
        """Get detailed statistics for a specific country."""
        self._logger.info(f"Getting details for {country_name}")
        data = self._source_repository.load_processed_data(data_id)
        
        country_data = data[data["Country/Region"] == country_name]
        
        if country_data.empty:
            raise ValueError(f"No data found for country: {country_name}")
        
        latest = country_data.sort_values("ObservationDate", ascending=False).head(1)
        
        # FIXED: Safe date conversion
        last_updated = latest["ObservationDate"].iloc[0]
        if isinstance(last_updated, str):
            last_updated_str = last_updated
        elif hasattr(last_updated, 'strftime'):
            last_updated_str = last_updated.strftime("%Y-%m-%d")
        else:
            last_updated_str = pd.Timestamp(last_updated).strftime("%Y-%m-%d")
        
        details = {
            "country": country_name,
            "confirmed": int(latest["Confirmed"].iloc[0]),
            "deaths": int(latest["Deaths"].iloc[0]),
            "recovered": int(latest["Recovered"].iloc[0]),
            "active": int(latest["Active"].iloc[0]),
            "last_updated": last_updated_str
        }
        
        # Gabungkan data populasi
        pop_data = self._load_population_data()
        if not pop_data.empty:
            pop_row = pop_data[pop_data['country'] == country_name]
            if not pop_row.empty:
                pop_info = pop_row.iloc[0].to_dict()
                # Ganti nama 'country' agar tidak bentrok
                pop_info.pop('country', None) 
                # Konversi tipe data jika perlu (contoh: int)
                if 'population_2024' in pop_info and pop_info['population_2024'] is not None:
                    pop_info['population_2024'] = int(pop_info['population_2024'])
                details.update(pop_info)
                
        return details
    
    def get_provinces(self, data_id: str, country_name: str) -> pd.DataFrame:
        """Get province breakdown for a country."""
        self._logger.info(f"Getting provinces for {country_name}")
        data = self._source_repository.load_processed_data(data_id)
        provinces = self._aggregator.aggregate_by_province(data, country_name)
        
        # Tambahkan data populasi (level negara) ke setiap provinsi
        pop_data = self._load_population_data()
        if not pop_data.empty and not provinces.empty:
            pop_row = pop_data[pop_data['country'] == country_name]
            if not pop_row.empty:
                provinces['population_2024'] = int(pop_row["population_2024"].iloc[0]) if pop_row["population_2024"].iloc[0] is not None else None
                provinces['image_url'] = pop_row["image_url"].iloc[0]
                provinces['alpha2'] = pop_row["alpha2"].iloc[0]
                provinces['region'] = pop_row["region"].iloc[0]
        
        # Bersihkan NaN/NaT menjadi None
        provinces = provinces.replace({np.nan: None, pd.NaT: None})
        
        return provinces
    
    def compare_countries(
        self,
        data_id: str,
        countries: list
    ) -> pd.DataFrame:
        """Compare statistics across multiple countries."""
        self._logger.info(f"Comparing countries: {countries}")
        data = self._source_repository.load_processed_data(data_id)
        # Muat data populasi dan teruskan ke aggregator
        pop_data = self._load_population_data()
        return self._aggregator.compare_countries(data, countries, pop_data)