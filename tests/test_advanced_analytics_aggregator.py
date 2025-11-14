# ===================================================================
# File: tests/test_advanced_analytics_aggregator.py (FIXED)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from src.application.aggregators.advanced_analytics_aggregator import AdvancedAnalyticsAggregator


@pytest.fixture
def sample_processed_data():
    """Sample data untuk testing advanced analytics"""
    dates = pd.date_range(start='2020-01-01', end='2020-03-31', freq='D')
    countries = ['US', 'China', 'Italy', 'Brazil', 'India'] * (len(dates) // 5)
    
    return pd.DataFrame({
        'ObservationDate': dates[:len(countries)],
        'Country/Region': countries,
        'Confirmed': np.random.randint(100, 100000, len(countries)),
        'Deaths': np.random.randint(0, 5000, len(countries)),
        'Recovered': np.random.randint(0, 80000, len(countries)),
        'DailyConfirmed': np.random.randint(0, 5000, len(countries)),
        'CFR': np.random.uniform(0.1, 10.0, len(countries)),
        'RecoveryRate': np.random.uniform(10.0, 90.0, len(countries))
    })


@pytest.fixture
def aggregator():
    return AdvancedAnalyticsAggregator()


class TestAdvancedAnalyticsAggregator:

    def test_detect_anomalies_isolation_forest(self, aggregator, sample_processed_data):
        """Test anomaly detection dengan Isolation Forest"""
        result = aggregator.detect_anomalies_isolation_forest(sample_processed_data, "Confirmed")
        
        assert isinstance(result, pd.DataFrame)
        assert "AnomalyScore" in result.columns
        assert "IsAnomaly" in result.columns
        assert "Country/Region" in result.columns
        assert len(result) > 0

    def test_detect_anomalies_different_metrics(self, aggregator, sample_processed_data):
        """Test anomaly detection dengan berbagai metric"""
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            result = aggregator.detect_anomalies_isolation_forest(sample_processed_data, metric)
            assert isinstance(result, pd.DataFrame)
            assert metric in result.columns

    def test_calculate_epidemic_waves(self, aggregator, sample_processed_data):
        """Test identifikasi gelombang epidemik"""
        result = aggregator.calculate_epidemic_waves(sample_processed_data, "US")
        
        assert isinstance(result, pd.DataFrame)
        assert "Date" in result.columns
        assert "DailyCases" in result.columns
        assert "MovingAverage" in result.columns
        assert "IsPeak" in result.columns
        assert "IsTrough" in result.columns

    def test_calculate_epidemic_waves_different_countries(self, aggregator, sample_processed_data):
        """Test epidemic waves untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            result = aggregator.calculate_epidemic_waves(sample_processed_data, country)
            assert isinstance(result, pd.DataFrame)

    def test_calculate_reproduction_number(self, aggregator, sample_processed_data):
        """Test perhitungan reproduction number"""
        result = aggregator.calculate_reproduction_number(sample_processed_data, "US")
        
        assert isinstance(result, pd.DataFrame)
        assert "Date" in result.columns
        assert "R_t" in result.columns
        assert "R_t_Smoothed" in result.columns
        assert "GrowthRate" in result.columns
        assert len(result) > 0

    def test_calculate_reproduction_number_different_serial_intervals(self, aggregator, sample_processed_data):
        """Test R_t dengan berbagai serial interval"""
        for interval in [5, 7, 10]:
            result = aggregator.calculate_reproduction_number(sample_processed_data, "US", interval)
            assert isinstance(result, pd.DataFrame)

    def test_perform_clustering_analysis(self, aggregator, sample_processed_data):
        """Test clustering analysis"""
        result = aggregator.perform_clustering_analysis(sample_processed_data, n_clusters=3)
        
        assert isinstance(result, dict)
        assert "clusters" in result
        assert "country_assignments" in result
        assert "inertia" in result
        assert len(result["clusters"]) == 3

    def test_perform_clustering_different_n_clusters(self, aggregator, sample_processed_data):
        """Test clustering dengan berbagai nilai n_clusters"""
        for n in [2, 3, 5]:
            result = aggregator.perform_clustering_analysis(sample_processed_data, n_clusters=n)
            assert len(result["clusters"]) == n

    def test_calculate_correlation_network(self, aggregator, sample_processed_data):
        """Test pembuatan correlation network"""
        result = aggregator.calculate_correlation_network(sample_processed_data, threshold=0.7)
        
        assert isinstance(result, dict)
        assert "nodes" in result
        assert "edges" in result
        assert "threshold" in result
        assert result["threshold"] == 0.7

    def test_calculate_correlation_network_different_thresholds(self, aggregator, sample_processed_data):
        """Test correlation network dengan berbagai threshold"""
        for threshold in [0.5, 0.7, 0.9]:
            result = aggregator.calculate_correlation_network(sample_processed_data, threshold)
            assert result["threshold"] == threshold

    def test_calculate_lag_correlation(self, aggregator, sample_processed_data):
        """Test perhitungan lag correlation"""
        result = aggregator.calculate_lag_correlation(sample_processed_data, "US", "China")
        
        assert isinstance(result, pd.DataFrame)
        assert "Lag" in result.columns
        assert "Correlation" in result.columns
        assert len(result) > 0

    def test_calculate_lag_correlation_different_country_pairs(self, aggregator, sample_processed_data):
        """Test lag correlation untuk berbagai pasangan negara"""
        country_pairs = [("US", "China"), ("Italy", "Brazil"), ("China", "India")]
        
        for country1, country2 in country_pairs:
            result = aggregator.calculate_lag_correlation(sample_processed_data, country1, country2)
            assert isinstance(result, pd.DataFrame)

    def test_calculate_resilience_index(self, aggregator, sample_processed_data):
        """Test perhitungan resilience index"""
        result = aggregator.calculate_resilience_index(sample_processed_data)
        
        assert isinstance(result, pd.DataFrame)
        assert "Country/Region" in result.columns
        assert "ResilienceIndex" in result.columns
        assert len(result) > 0
        assert (result["ResilienceIndex"] >= 0).all()
        assert (result["ResilienceIndex"] <= 100).all()

    def test_resilience_index_sorted(self, aggregator, sample_processed_data):
        """Test resilience index terurut descending"""
        result = aggregator.calculate_resilience_index(sample_processed_data)
        resilience_scores = result["ResilienceIndex"].values
        assert all(resilience_scores[i] >= resilience_scores[i+1] for i in range(len(resilience_scores)-1))

    def test_detect_change_points(self, aggregator, sample_processed_data):
        """Test change point detection"""
        result = aggregator.detect_change_points(sample_processed_data, "US")
        
        # Bisa return DataFrame kosong jika library ruptures tidak tersedia
        assert isinstance(result, pd.DataFrame)

    def test_safe_convert_to_float(self, aggregator):
        """Test safe conversion ke float"""
        # Test berbagai tipe data
        test_cases = [
            (10, 10.0),
            ("10.5", 10.5),
            (None, 0.0),
            (np.nan, 0.0),
            ([], 0.0)
        ]
        
        for input_val, expected in test_cases:
            result = aggregator._safe_convert_to_float(input_val)
            assert result == expected

    def test_safe_convert_to_float_infinity(self, aggregator):
        """Test safe conversion untuk infinity values"""
        # Test positive infinity
        result = aggregator._safe_convert_to_float(float('inf'))
        assert result == 0.0
        
        # Test negative infinity  
        result = aggregator._safe_convert_to_float(float('-inf'))
        assert result == 0.0

    def test_safe_abs(self, aggregator):
        """Test safe absolute value"""
        test_cases = [
            (10, 10.0),
            (-5.5, 5.5),
            (None, 0.0),
            ("invalid", 0.0)
        ]
        
        for input_val, expected in test_cases:
            result = aggregator._safe_abs(input_val)
            assert result == expected

    def test_aggregator_empty_data(self, aggregator):
        """Test aggregator dengan data kosong"""
        empty_data = pd.DataFrame()
        
        with pytest.raises((ValueError, KeyError)):
            aggregator.detect_anomalies_isolation_forest(empty_data, "Confirmed")

    def test_aggregator_missing_columns(self, aggregator):
        """Test aggregator dengan kolom yang tidak lengkap"""
        incomplete_data = pd.DataFrame({
            'Country/Region': ['US', 'China'],
            'Confirmed': [100000, 80000]
            # Missing required columns
        })
        
        with pytest.raises((KeyError, ValueError)):
            aggregator.detect_anomalies_isolation_forest(incomplete_data, "Confirmed")

    def test_resilience_index_extreme_values(self, aggregator, sample_processed_data):
        """Test resilience index dengan nilai ekstrem"""
        extreme_data = sample_processed_data.copy()
        extreme_data.loc[0, 'CFR'] = 100.0  # CFR sangat tinggi
        extreme_data.loc[0, 'RecoveryRate'] = 0.0  # Recovery rate 0
        
        result = aggregator.calculate_resilience_index(extreme_data)
        
        # Resilience index harus tetap dalam range 0-100
        assert (result["ResilienceIndex"] >= 0).all()
        assert (result["ResilienceIndex"] <= 100).all()