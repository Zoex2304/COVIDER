# ===================================================================
# File: tests/test_transformers_enhanced.py
# (File tes baru untuk transformer 260 baris Anda)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from src.application.transformers.covid_data_transformer import CovidDataTransformer, TimeSeriesTransformer

# sample_raw_data fixture diambil dari conftest.py

@pytest.fixture(scope="module")
def transformer():
    return CovidDataTransformer()

@pytest.fixture(scope="module")
def ts_transformer():
    return TimeSeriesTransformer()

@pytest.fixture(scope="module")
def transformed_data(transformer, sample_raw_data):
    """Data yang sudah ditransformasi oleh pipeline utama."""
    return transformer.transform(sample_raw_data.copy())

class TestCovidDataTransformer:

    def test_transform_pipeline(self, transformed_data, sample_raw_data):
        """Tes pipeline transform utama."""
        assert len(transformed_data) == len(sample_raw_data)
        assert "SNo" not in transformed_data.columns
        assert "Year" in transformed_data.columns
        assert "Active" in transformed_data.columns
        assert "CFR" in transformed_data.columns
        assert transformed_data["Country/Region"].eq("China").all()
        assert pd.api.types.is_datetime64_any_dtype(transformed_data["ObservationDate"])

    def test_add_temporal_features(self, transformed_data):
        """Tes apakah fitur temporal ditambahkan."""
        assert "Year" in transformed_data.columns
        assert "Month" in transformed_data.columns
        assert "DayOfWeek" in transformed_data.columns
        assert transformed_data["Year"].iloc[0] == 2020
        assert transformed_data["Month"].iloc[0] == 1
        assert transformed_data["DayOfWeek"].iloc[0] == 2 # Rabu

    def test_calculate_derived_metrics(self, transformed_data):
        """Tes metrik turunan (Active, CFR)."""
        # Cek baris 1 (Anhui, 22 Jan): 1 Conf, 0 Death, 0 Rec
        assert transformed_data["Active"].iloc[0] == 1
        # Cek baris terakhir (Anhui, 24 Jan): 15 Conf, 0 Death, 2 Rec
        assert transformed_data["Active"].iloc[4] == 13
        assert "CFR" in transformed_data.columns
        assert "RecoveryRate" in transformed_data.columns
        # Cek baris terakhir: 2/15 = 13.33%
        assert transformed_data["RecoveryRate"].iloc[4] == 13.33

    def test_active_cases_non_negative(self, transformer):
        """Tes active cases tidak boleh negatif."""
        data = pd.DataFrame({
            "ObservationDate": ["01/22/2020"],
            "Country/Region": ["Testland"],
            "Confirmed": [10], "Deaths": [5], "Recovered": [10] # 10 - 5 - 10 = -5
        })
        result = transformer.transform(data)
        assert result["Active"].iloc[0] == 0 # Harus di-clip ke 0

class TestTimeSeriesTransformer:

    def test_add_daily_changes(self, ts_transformer, transformed_data):
        """Tes penambahan kasus harian per grup."""
        data_with_daily = ts_transformer.add_daily_changes(transformed_data.copy())
        
        assert "DailyConfirmed" in data_with_daily.columns
        assert "DailyDeaths" in data_with_daily.columns
        
        # Cek Anhui 23 Jan: 9 Conf (sebelumnya 1) -> Daily = 8
        anhui_23 = data_with_daily[
            (data_with_daily["Province/State"] == "Anhui") & 
            (data_with_daily["ObservationDate"] == "2020-01-23")
        ]
        assert anhui_23["DailyConfirmed"].iloc[0] == 8
        
        # Cek Anhui 24 Jan: 15 Conf (sebelumnya 9) -> Daily = 6
        anhui_24 = data_with_daily[
            (data_with_daily["Province/State"] == "Anhui") & 
            (data_with_daily["ObservationDate"] == "2020-01-24")
        ]
        assert anhui_24["DailyConfirmed"].iloc[0] == 6
        
        # Cek Beijing 23 Jan: 22 Conf (sebelumnya 14) -> Daily = 8
        beijing_23 = data_with_daily[
            (data_with_daily["Province/State"] == "Beijing") & 
            (data_with_daily["ObservationDate"] == "2020-01-23")
        ]
        assert beijing_23["DailyConfirmed"].iloc[0] == 8
        
        # Cek hari pertama harus 0 (karena fillna(0))
        assert data_with_daily["DailyConfirmed"].iloc[0] == 0 # Anhui 22 Jan
        assert data_with_daily["DailyConfirmed"].iloc[1] == 0 # Beijing 22 Jan

    def test_daily_changes_non_negative(self, ts_transformer):
        """Tes kasus harian tidak boleh negatif (karena koreksi data)."""
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [100, 90] # Koreksi data
        })
        result = ts_transformer.add_daily_changes(data)
        assert result["DailyConfirmed"].iloc[1] == 0 # Harus di-clip ke 0

    def test_add_moving_averages(self, ts_transformer, transformed_data):
        """Tes moving average."""
        data_with_daily = ts_transformer.add_daily_changes(transformed_data.copy())
        data_with_ma = ts_transformer.add_moving_averages(data_with_daily, windows=[7])
        
        assert "MA7DailyConfirmed" in data_with_ma.columns

    def test_add_growth_rates(self, ts_transformer, transformed_data):
        """Tes growth rate."""
        data_with_growth = ts_transformer.add_growth_rates(transformed_data.copy())
        
        assert "ConfirmedGrowthRate" in data_with_growth.columns
        
        # Cek Anhui 23 Jan: (9-1)/1 * 100 = 800%
        anhui_23 = data_with_growth[
            (data_with_growth["Province/State"] == "Anhui") & 
            (data_with_growth["ObservationDate"] == "2020-01-23")
        ]
        assert anhui_23["ConfirmedGrowthRate"].iloc[0] == 800.0
        
        # Cek hari pertama (rate 0)
        assert data_with_growth["ConfirmedGrowthRate"].iloc[0] == 0.0

    def test_add_doubling_time(self, ts_transformer, transformed_data):
        """Tes doubling time."""
        data_with_doubling = ts_transformer.add_doubling_time(transformed_data.copy())
        
        assert "DoublingTime" in data_with_doubling.columns
        # Cek hari pertama (growth 0 -> doubling time inf -> 999)
        assert data_with_doubling["DoublingTime"].iloc[0] == 999.0