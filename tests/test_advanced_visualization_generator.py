# ===================================================================
# File: tests/test_advanced_visualization_generator.py (FIXED)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # NON-INTERACTIVE BACKEND
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from src.application.reports.advanced_visualization_generator import AdvancedVisualizationGenerator


@pytest.fixture
def anomaly_data():
    """Sample data untuk anomaly detection"""
    return pd.DataFrame({
        'Country/Region': ['US', 'China', 'Italy', 'Brazil', 'India', 'Outlier1', 'Outlier2'],
        'Confirmed': [100000, 80000, 50000, 40000, 30000, 5000, 200000],
        'Deaths': [5000, 3000, 2000, 1500, 1000, 4000, 100],
        'Recovered': [80000, 60000, 40000, 30000, 20000, 100, 190000],
        'AnomalyScore': [-0.8, -0.6, -0.4, -0.3, -0.2, -1.5, -1.8],
        'IsAnomaly': [False, False, False, False, False, True, True]
    })


@pytest.fixture
def wave_data():
    """Sample data untuk epidemic waves"""
    dates = pd.date_range(start='2020-01-01', end='2020-06-30', freq='D')
    daily_cases = np.abs(np.sin(np.arange(len(dates)) * 0.1) * 1000 + 
                        np.random.normal(0, 100, len(dates))).astype(int)
    
    return pd.DataFrame({
        'Date': dates,
        'DailyCases': daily_cases,
        'MovingAverage': pd.Series(daily_cases).rolling(7, center=True).mean().fillna(0),
        'IsPeak': [False] * (len(dates) - 3) + [True] * 3,
        'IsTrough': [True] * 3 + [False] * (len(dates) - 3)
    })


@pytest.fixture
def rt_data():
    """Sample data untuk reproduction number"""
    dates = pd.date_range(start='2020-01-01', end='2020-04-30', freq='D')
    return pd.DataFrame({
        'Date': dates,
        'Confirmed': np.cumsum(np.random.randint(100, 1000, len(dates))),
        'R_t_Smoothed': np.random.uniform(0.7, 2.5, len(dates))
    })


@pytest.fixture
def cluster_data():
    """Sample data untuk clustering"""
    return {
        'country_assignments': [
            {'Country': 'US', 'Cluster': 0, 'Confirmed': 100000, 'Deaths': 5000, 'CFR': 5.0, 'RecoveryRate': 80.0},
            {'Country': 'China', 'Cluster': 1, 'Confirmed': 80000, 'Deaths': 3000, 'CFR': 3.75, 'RecoveryRate': 75.0},
            {'Country': 'Italy', 'Cluster': 0, 'Confirmed': 50000, 'Deaths': 2000, 'CFR': 4.0, 'RecoveryRate': 80.0},
            {'Country': 'Brazil', 'Cluster': 2, 'Confirmed': 40000, 'Deaths': 1500, 'CFR': 3.75, 'RecoveryRate': 75.0},
            {'Country': 'India', 'Cluster': 1, 'Confirmed': 30000, 'Deaths': 1000, 'CFR': 3.33, 'RecoveryRate': 66.67}
        ]
    }


@pytest.fixture
def lag_data():
    """Sample data untuk lag correlation"""
    return pd.DataFrame({
        'Lag': range(-10, 11),
        'Correlation': np.sin(np.arange(-10, 11) * 0.3) * 0.8
    })


@pytest.fixture
def resilience_data():
    """Sample data untuk resilience ranking"""
    return pd.DataFrame({
        'Country/Region': ['New Zealand', 'Australia', 'Taiwan', 'Singapore', 'South Korea', 
                          'Japan', 'Vietnam', 'Thailand', 'Germany', 'Canada'],
        'ResilienceIndex': [95.0, 92.5, 90.0, 88.5, 87.0, 85.5, 84.0, 82.5, 81.0, 79.5]
    })


@pytest.fixture
def sample_processed_data():
    """Sample data untuk correlation heatmap"""
    dates = pd.date_range(start='2020-01-01', end='2020-03-31', freq='D')
    countries = ['US', 'China', 'Italy', 'Brazil', 'India']
    
    data = []
    for date in dates:
        for country in countries:
            data.append({
                'ObservationDate': date,
                'Country/Region': country,
                'Confirmed': np.random.randint(1000, 100000)
            })
    
    return pd.DataFrame(data)


@pytest.fixture
def generator():
    return AdvancedVisualizationGenerator()


@pytest.fixture(autouse=True)
def cleanup_matplotlib_figures():
    """
    Automatically close all matplotlib figures after each test.
    
    This fixture uses autouse=True to run for every test automatically,
    ensuring proper resource cleanup and preventing memory leaks.
    """
    yield  # Test runs here
    plt.close('all')  # Clean up after test


class TestAdvancedVisualizationGenerator:

    def test_generate_anomaly_detection_plot(self, generator, anomaly_data):
        """Test pembuatan plot anomaly detection"""
        fig = generator.generate_anomaly_detection_plot(anomaly_data, "Confirmed")
        
        assert isinstance(fig, Figure)
        # Verify plot memiliki axes
        assert len(fig.axes) > 0

    def test_generate_anomaly_detection_plot_different_metrics(self, generator, anomaly_data):
        """Test anomaly plot dengan berbagai metric"""
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            fig = generator.generate_anomaly_detection_plot(anomaly_data, metric)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generate_epidemic_waves_plot(self, generator, wave_data):
        """Test pembuatan plot epidemic waves"""
        fig = generator.generate_epidemic_waves_plot(wave_data, "US")
        
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 2  # Should have 2 subplots

    def test_generate_epidemic_waves_plot_different_countries(self, generator, wave_data):
        """Test epidemic waves plot untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            fig = generator.generate_epidemic_waves_plot(wave_data, country)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generate_rt_plot(self, generator, rt_data):
        """Test pembuatan plot reproduction number"""
        fig = generator.generate_rt_plot(rt_data, "US")
        
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 2  # Should have 2 subplots

    def test_generate_rt_plot_different_countries(self, generator, rt_data):
        """Test R_t plot untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            fig = generator.generate_rt_plot(rt_data, country)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generate_cluster_plot(self, generator, cluster_data):
        """Test pembuatan plot clustering"""
        fig = generator.generate_cluster_plot(cluster_data)
        
        assert isinstance(fig, Figure)
        # PERBAIKAN: Cluster plot memiliki 4 axes (2 subplots + 2 colorbars)
        assert len(fig.axes) == 4

    def test_generate_correlation_heatmap_advanced(self, generator, sample_processed_data):
        """Test pembuatan advanced correlation heatmap"""
        countries = ['US', 'China', 'Italy', 'Brazil']
        fig = generator.generate_correlation_heatmap_advanced(sample_processed_data, countries)
        
        assert isinstance(fig, Figure)

    def test_generate_correlation_heatmap_different_country_lists(self, generator, sample_processed_data):
        """Test correlation heatmap dengan berbagai daftar negara"""
        country_lists = [
            ['US', 'China'],
            ['US', 'China', 'Italy'],
            ['US', 'China', 'Italy', 'Brazil', 'India']
        ]
        
        for countries in country_lists:
            fig = generator.generate_correlation_heatmap_advanced(sample_processed_data, countries)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generate_lag_correlation_plot(self, generator, lag_data):
        """Test pembuatan plot lag correlation"""
        fig = generator.generate_lag_correlation_plot(lag_data, "US", "China")
        
        assert isinstance(fig, Figure)

    def test_generate_lag_correlation_plot_different_pairs(self, generator, lag_data):
        """Test lag correlation plot untuk berbagai pasangan negara"""
        country_pairs = [("US", "China"), ("Italy", "Brazil"), ("China", "India")]
        
        for country1, country2 in country_pairs:
            fig = generator.generate_lag_correlation_plot(lag_data, country1, country2)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generate_resilience_ranking_plot(self, generator, resilience_data):
        """Test pembuatan plot resilience ranking"""
        fig = generator.generate_resilience_ranking_plot(resilience_data, top_n=10)
        
        assert isinstance(fig, Figure)

    def test_generate_resilience_ranking_plot_different_top_n(self, generator, resilience_data):
        """Test resilience ranking plot dengan berbagai top_n"""
        for top_n in [5, 10, 15]:
            fig = generator.generate_resilience_ranking_plot(resilience_data, top_n=top_n)
            assert isinstance(fig, Figure)
            plt.close(fig)  # Close each figure in loop

    def test_generator_missing_columns(self, generator):
        """Test generator dengan data yang kolomnya tidak lengkap"""
        incomplete_data = pd.DataFrame({
            'Country/Region': ['US', 'China'],
            'Confirmed': [100000, 80000]
            # Missing required columns: Deaths, IsAnomaly, etc.
        })
        
        with pytest.raises((KeyError, ValueError)):
            generator.generate_anomaly_detection_plot(incomplete_data, "Confirmed")

    def test_generator_empty_data(self, generator):
        """Test generator dengan data kosong"""
        empty_data = pd.DataFrame()
        
        with pytest.raises((KeyError, ValueError)):
            generator.generate_anomaly_detection_plot(empty_data, "Confirmed")

    def test_plot_titles_and_labels(self, generator, anomaly_data):
        """Test bahwa plot memiliki title dan labels yang sesuai"""
        fig = generator.generate_anomaly_detection_plot(anomaly_data, "Confirmed")
        
        # Check bahwa axes memiliki title
        ax = fig.axes[0]
        assert ax.get_title() != ""
        assert ax.get_xlabel() != ""
        assert ax.get_ylabel() != ""

    def test_multiple_plot_generation(self, generator, anomaly_data, wave_data, rt_data):
        """Test generate multiple plots berturut-turut"""
        # Generate beberapa plot berturut-turut untuk test stability
        fig1 = generator.generate_anomaly_detection_plot(anomaly_data, "Confirmed")
        fig2 = generator.generate_epidemic_waves_plot(wave_data, "US")
        fig3 = generator.generate_rt_plot(rt_data, "China")
        
        assert isinstance(fig1, Figure)
        assert isinstance(fig2, Figure)
        assert isinstance(fig3, Figure)
        
        # Explicitly close figures (autouse fixture will also clean up)
        plt.close(fig1)
        plt.close(fig2)
        plt.close(fig3)