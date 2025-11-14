# ===================================================================
# File: tests/test_aggregators_expanded.py
# (File tes baru untuk semua aggregator)
# ===================================================================

import pytest
import pandas as pd
from src.application.aggregators.temporal_aggregator import TemporalAggregator
from src.application.aggregators.geographical_aggregator import GeographicalAggregator
from src.application.aggregators.statistical_aggregator import StatisticalAggregator
from datetime import datetime

# sample_processed_data fixture diambil dari conftest.py

class TestTemporalAggregator:

    @pytest.fixture(scope="class")
    def aggregator(self):
        return TemporalAggregator()

    def test_aggregate_daily_global(self, aggregator, sample_processed_data):
        result = aggregator.aggregate_daily_global(sample_processed_data)
        
        assert len(result) == 3 # 3 hari unik
        # Cek 24 Jan (150 + 2 + 5 = 157)
        day_3 = result.iloc[-1]
        assert day_3["Confirmed"] == 157
        assert day_3["Deaths"] == 6
        assert day_3["Recovered"] == 21
        assert day_3["DailyConfirmed"] == 33 # (157 - (120+1))

    def test_get_time_range(self, aggregator, sample_processed_data):
        result = aggregator.get_time_range(sample_processed_data)
        assert result["start_date"] == datetime(2020, 1, 22)
        assert result["end_date"] == datetime(2020, 1, 24)
        assert result["total_days"] == 2

class TestGeographicalAggregator:

    @pytest.fixture(scope="class")
    def aggregator(self):
        return GeographicalAggregator()

    def test_aggregate_by_country(self, aggregator, sample_processed_data):
        """Tes harus mengambil data TERBARU per negara."""
        result = aggregator.aggregate_by_country(sample_processed_data)
        
        assert len(result) == 3 # 3 negara unik
        
        # Cek China (data 24 Jan)
        china = result[result["Country/Region"] == "China"].iloc[0]
        assert china["Confirmed"] == 150
        assert china["CFR"] == 3.33
        
        # Cek US (data 24 Jan)
        us = result[result["Country/Region"] == "US"].iloc[0]
        assert us["Confirmed"] == 2
        assert us["RecoveryRate"] == 50.0

        # Cek Italy (data 24 Jan)
        italy = result[result["Country/Region"] == "Italy"].iloc[0]
        assert italy["Confirmed"] == 5
        assert italy["CFR"] == 20.0

    def test_get_top_countries(self, aggregator, sample_processed_data):
        result = aggregator.get_top_countries(sample_processed_data, metric="Confirmed", n=2)
        assert len(result) == 2
        assert result.iloc[0]["Country/Region"] == "China"
        assert result.iloc[1]["Country/Region"] == "Italy"

    def test_get_country_timeline(self, aggregator, sample_processed_data):
        result = aggregator.get_country_timeline(sample_processed_data, "US")
        assert len(result) == 2
        assert result["Confirmed"].iloc[0] == 1
        assert result["Confirmed"].iloc[1] == 2
        assert result["DailyConfirmed"].iloc[1] == 1

class TestStatisticalAggregator:

    @pytest.fixture(scope="class")
    def aggregator(self):
        return StatisticalAggregator()

    def test_calculate_global_metrics(self, aggregator, sample_processed_data):
        """Tes metrik global (berdasarkan data TERBARU)."""
        result = aggregator.calculate_global_metrics(sample_processed_data)
        
        # Data terbaru: China(150), US(2), Italy(5)
        assert result["total_confirmed"] == 157
        assert result["total_deaths"] == 6
        assert result["total_recovered"] == 21
        assert result["as_of_date"] == "2020-01-24"
        assert result["global_cfr"] == round(6/157 * 100, 2)

    def test_calculate_correlation_matrix(self, aggregator, sample_processed_data):
        result = aggregator.calculate_correlation_matrix(sample_processed_data)
        
        assert "Confirmed" in result.columns
        assert "CFR" in result.columns
        assert result.shape == (6, 6) # Confirmed, Deaths, Recovered, Active, CFR, RecoveryRate
        assert result.loc["Confirmed", "Confirmed"] == 1.0