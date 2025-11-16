# ===================================================================
# File: src/application/aggregators/table_aggregator.py
# (File baru untuk memindahkan logika dari API ke aggregator)
# ===================================================================

import logging
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, List

class TableAggregator:
    """
    Mengagregasi data untuk endpoint tabel, 
    menggabungkan data COVID dengan data populasi.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)

    def _merge_population_data(
        self, 
        covid_data: pd.DataFrame, 
        pop_data: pd.DataFrame, 
        country_col: str = "Country/Region"
    ) -> pd.DataFrame:
        """Helper untuk menggabungkan data populasi."""
        if pop_data.empty:
            return covid_data
            
        merged = pd.merge(
            covid_data,
            pop_data,
            left_on=country_col,
            right_on="country",
            how="left"
        )
        # Hapus kolom duplikat dan bersihkan NaN
        merged = merged.drop(columns=['country'], errors='ignore')
        merged = merged.replace({np.nan: None, pd.NaT: None})
        return merged

    def aggregate_paginated_data(
        self,
        covid_data: pd.DataFrame,
        pop_data: pd.DataFrame,
        page: int,
        page_size: int,
        sort_by: str,
        sort_order: str
    ) -> Dict[str, Any]:
        """
        Mengambil data COVID terbaru per negara, menggabungkan populasi,
        dan menerapkan sorting serta paginasi.
        """
        self._logger.info("Aggregating paginated table data")
        
        # 1. Dapatkan data terbaru per negara
        latest = covid_data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        # 2. Gabungkan dengan data populasi
        latest = self._merge_population_data(latest, pop_data, "Country/Region")

        # 3. Terapkan sorting
        ascending = sort_order.lower() == "asc"
        if sort_by in latest.columns:
            latest = latest.sort_values(sort_by, ascending=ascending)
        else:
            self._logger.warning(f"Sort column '{sort_by}' not found, using default 'Confirmed'.")
            latest = latest.sort_values("Confirmed", ascending=False)
        
        # 4. Terapkan paginasi
        total_records = len(latest)
        total_pages = (total_records + page_size - 1) // page_size
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        paginated = latest.iloc[start_idx:end_idx]
        
        # 5. Konversi ke dict
        result = paginated.to_dict(orient="records")
        
        return {
            "data": result,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_records": total_records,
                "total_pages": total_pages,
                "sort_by": sort_by,
                "sort_order": sort_order
            }
        }

    def aggregate_daily_summary(
        self,
        daily_data: pd.DataFrame,
        pop_data: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Mengambil ringkasan harian dan menggabungkan data populasi.
        """
        self._logger.info("Aggregating daily summary data")
        
        summary = daily_data.groupby("Country/Region").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index()
        
        # Gabungkan dengan data populasi
        summary = self._merge_population_data(summary, pop_data, "Country/Region")
        
        return summary

    def aggregate_country_timeline(
        self,
        country_data: pd.DataFrame,
        pop_data: pd.DataFrame,
        country_name: str
    ) -> pd.DataFrame:
        """
        Mengambil timeline negara dan menambahkan data populasi (statis).
        """
        self._logger.info(f"Aggregating timeline for {country_name}")
        
        timeline = country_data.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index().sort_values("ObservationDate", ascending=False)

        # Ambil data populasi untuk negara ini
        pop_row = pop_data[pop_data['country'] == country_name]
        
        # Tambahkan data populasi sebagai kolom baru di setiap baris
        if not pop_row.empty:
            pop_info = pop_row.iloc[0].to_dict()
            timeline['population_2024'] = int(pop_info['population_2024']) if pop_info['population_2024'] is not None else None
            timeline['image_url'] = pop_info['image_url']
            timeline['region'] = pop_info['region']
            timeline['alpha2'] = pop_info['alpha2']

        # Bersihkan NaN/NaT
        timeline = timeline.replace({np.nan: None, pd.NaT: None})
        
        return timeline