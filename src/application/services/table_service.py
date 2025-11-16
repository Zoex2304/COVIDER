# ===================================================================
# File: src/application/services/table_service.py
# (File baru untuk memindahkan logika dari API ke service)
# ===================================================================

import logging
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List
from src.domain.repositories import DataSourceRepository
from src.application.aggregators.table_aggregator import TableAggregator
from src.application.aggregators.population_aggregator import PopulationAggregator

class TableService:
    """
    Service untuk semua logika bisnis yang terkait dengan endpoint 'Tables'.
    """
    
    def __init__(self, source_repository: DataSourceRepository):
        self._source_repository = source_repository
        self._aggregator = TableAggregator()
        self._logger = logging.getLogger(self.__class__.__name__)
        
        # Inisialisasi aggregator dan cache untuk data populasi
        self._population_aggregator = PopulationAggregator()
        self._population_data: Optional[pd.DataFrame] = None
        
        # Pre-load data COVID, karena semua metode membutuhkannya
        try:
            self._covid_data = self._source_repository.load_processed_data("covid_19_processed.csv")
        except FileNotFoundError:
            self._logger.critical("Data COVID-19 utama 'covid_19_processed.csv' tidak ditemukan.")
            self._covid_data = pd.DataFrame()

    def _load_population_data(self) -> pd.DataFrame:
        """
        Memuat dan memproses data populasi, menggunakan cache internal.
        """
        if self._population_data is None:
            self._logger.info("Loading and caching population data for TableService")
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
                        # Tambahkan pemetaan lain di sini jika ditemukan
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

    def get_paginated_all_data(
        self, 
        page: int, 
        page_size: int, 
        sort_by: str, 
        sort_order: str
    ) -> Dict[str, Any]:
        """
        Mendapatkan data paginasi yang telah digabung dengan populasi.
        """
        if self._covid_data.empty:
            raise FileNotFoundError("Data COVID tidak dapat dimuat.")
            
        pop_data = self._load_population_data()
        
        return self._aggregator.aggregate_paginated_data(
            self._covid_data, pop_data, page, page_size, sort_by, sort_order
        )

    def get_countries_list(self) -> List[str]:
        """
        Mendapatkan daftar unik nama negara.
        """
        if self._covid_data.empty:
            return []
            
        countries = sorted(self._covid_data["Country/Region"].unique().tolist())
        return countries

    def get_daily_summary(self, date: Optional[str]) -> pd.DataFrame:
        """
        Mendapatkan ringkasan harian, digabung dengan data populasi.
        """
        if self._covid_data.empty:
            raise FileNotFoundError("Data COVID tidak dapat dimuat.")

        if date:
            target_date = pd.to_datetime(date)
            daily_data = self._covid_data[self._covid_data["ObservationDate"] == target_date]
            if daily_data.empty:
                raise ValueError("No data for specified date")
        else:
            # Get latest date
            latest_date = self._covid_data["ObservationDate"].max()
            daily_data = self._covid_data[self._covid_data["ObservationDate"] == latest_date]
            date = latest_date.strftime("%Y-%m-%d") if pd.notna(latest_date) else None
        
        pop_data = self._load_population_data()
        
        summary = self._aggregator.aggregate_daily_summary(daily_data, pop_data)
        
        # Tambahkan tanggal kembali untuk respons
        summary['date_summary'] = date
        return summary

    def get_country_timeline_table(self, country_name: str) -> pd.DataFrame:
        """
        Mendapatkan timeline negara, digabung dengan data populasi.
        """
        if self._covid_data.empty:
            raise FileNotFoundError("Data COVID tidak dapat dimuat.")
            
        country_data = self._covid_data[self._covid_data["Country/Region"] == country_name]
        
        if country_data.empty:
            raise ValueError(f"No data for country: {country_name}")
            
        pop_data = self._load_population_data()
        
        return self._aggregator.aggregate_country_timeline(country_data, pop_data, country_name)