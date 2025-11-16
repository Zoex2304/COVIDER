# ===================================================================
# File: src/application/aggregators/population_aggregator.py
# (File baru untuk fitur populasi)
# ===================================================================

import logging
import pandas as pd
import numpy as np
from typing import List

class PopulationAggregator:
    """
    Mengagregasi dan membersihkan data populasi dunia.
    
    Tanggung jawab kelas ini adalah untuk mengambil DataFrame mentah 
    dari file populasi dan mengubahnya menjadi format yang bersih 
    dan siap pakai, termasuk konversi tipe data dan pemilihan kolom.
    """
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._columns_to_keep = [
            "country",
            "population_2024",
            "image_url",
            "alpha2",
            "alpha3",
            "region",
            "subregion"
        ]

    def aggregate_population_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Membersihkan dan memformat data populasi.
        
        Args:
            data: DataFrame mentah yang dimuat dari 'world_population_merged.csv'
            
        Returns:
            DataFrame yang sudah dibersihkan dan diformat.
        """
        self._logger.info("Aggregating and cleaning population data")
        
        # 1. Pastikan semua kolom yang diperlukan ada
        available_columns = [col for col in self._columns_to_keep if col in data.columns]
        if not available_columns:
            self._logger.error("No required population columns found in data")
            return pd.DataFrame(columns=self._columns_to_keep)
            
        df = data[available_columns].copy()

        # 2. Bersihkan kolom 'population_2024' (menghapus koma dan konversi ke int)
        if "population_2024" in df.columns:
            df["population_2024"] = (
                df["population_2024"]
                .replace(r'[\,,]', '', regex=True)  # Hapus koma
                .fillna(0)
            )
            df["population_2024"] = pd.to_numeric(
                df["population_2024"], 
                errors='coerce'
            ).fillna(0).astype(int)
        
        # 3. Bersihkan 'image_url' (ganti NaN dengan None agar menjadi null di JSON)
        if "image_url" in df.columns:
            df["image_url"] = df["image_url"].where(pd.notna(df["image_url"]), None)
            
        # 4. Ganti NaN lainnya dengan None
        df = df.replace({np.nan: None})

        # 5. Urutkan berdasarkan populasi sebagai default
        if "population_2024" in df.columns:
            df = df.sort_values("population_2024", ascending=False).reset_index(drop=True)
        
        self._logger.info(f"Population data aggregation complete. Shape: {df.shape}")
        return df