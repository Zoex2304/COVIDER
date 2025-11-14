# ===================================================================
# File: tests/test_aggregators_expanded.py
# (Final corrected version - fixed daily calculation)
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
        
        # PERBAIKAN:
        # Hari 3 (24 Jan): Total = 157
        # Hari 2 (23 Jan): Total = 120 (China) + 1 (US) = 121
        # DailyConfirmed = 157 - 121 = 36
        assert day_3["DailyConfirmed"] == 36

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

    def test_calculate_mortality_rates(self, aggregator, sample_processed_data):
        """Tes perhitungan mortality rates."""
        result = aggregator.calculate_mortality_rates(sample_processed_data)
        
        # Should filter countries with >= 100 cases
        assert len(result) == 1  # Only China has >= 100 cases
        assert result.iloc[0]["Country/Region"] == "China"
        assert result.iloc[0]["CFR"] == 3.33

    def test_calculate_recovery_rates(self, aggregator, sample_processed_data):
        """Tes perhitungan recovery rates."""
        result = aggregator.calculate_recovery_rates(sample_processed_data)
        
        # Should filter countries with >= 100 cases
        assert len(result) == 1  # Only China has >= 100 cases
        assert result.iloc[0]["Country/Region"] == "China"
        assert result.iloc[0]["RecoveryRate"] == 14.0

    def test_calculate_distribution_stats(self, aggregator, sample_processed_data):
        """Tes statistik distribusi."""
        result = aggregator.calculate_distribution_stats(sample_processed_data, "Confirmed")
        
        assert result["metric"] == "Confirmed"
        assert result["mean"] > 0
        assert result["min"] > 0
        assert result["max"] == 150  # China has the highest
        assert result["total"] == 157

    def test_identify_outliers(self, aggregator, sample_processed_data):
        """Tes identifikasi outliers."""
        result = aggregator.identify_outliers(sample_processed_data, "Confirmed")
        
        # China should be identified as outlier (much higher than others)
        assert len(result) == 1
        assert result.iloc[0]["Country/Region"] == "China"
        assert result.iloc[0]["IsOutlier"] == True

    def test_calculate_growth_statistics(self, aggregator, sample_processed_data):
        """Tes statistik pertumbuhan."""
        # First add growth rates to the data
        from src.application.transformers.covid_data_transformer import TimeSeriesTransformer
        ts_transformer = TimeSeriesTransformer()
        data_with_growth = ts_transformer.add_growth_rates(sample_processed_data)
        
        result = aggregator.calculate_growth_statistics(data_with_growth)
        
        assert "avg_global_growth_rate" in result
        assert "max_growth_rate" in result
        assert "min_growth_rate" in result

    def test_calculate_case_progression(self, aggregator, sample_processed_data):
        """Tes progresi kasus."""
        result = aggregator.calculate_case_progression(sample_processed_data)
        
        assert "ObservationDate" in result.columns
        assert "Confirmed" in result.columns
        assert "Resolved" in result.columns
        assert "ResolvedRate" in result.columns
        
        # Check latest date
        latest = result.iloc[-1]
        assert latest["Confirmed"] == 157
        assert latest["Resolved"] == 27  # Deaths(6) + Recovered(21)
        assert latest["ResolvedRate"] == round(27/157 * 100, 2)