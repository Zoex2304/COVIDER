# ===================================================================
# File: tests/test_advanced_analytics_service.py (FIXED)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # NON-INTERACTIVE BACKEND
from unittest.mock import MagicMock, patch
from matplotlib.figure import Figure
from src.application.services.advanced_analytics_service import AdvancedAnalyticsService
from src.domain.repositories import DataSourceRepository


@pytest.fixture
def sample_processed_data():
    """Sample data untuk testing"""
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
def mock_repo(mocker, sample_processed_data):
    """Mock DataSourceRepository"""
    repo = mocker.MagicMock(spec=DataSourceRepository)
    repo.load_processed_data.return_value = sample_processed_data
    return repo


@pytest.fixture
def service(mock_repo):
    return AdvancedAnalyticsService(mock_repo)


class TestAdvancedAnalyticsService:

    def test_service_initialization(self, mock_repo):
        """Test inisialisasi service"""
        service = AdvancedAnalyticsService(mock_repo)
        assert service._source_repository == mock_repo
        assert service._aggregator is not None
        assert service._generator is not None

    def test_detect_anomalies(self, service, mock_repo):
        """Test service method untuk anomaly detection"""
        result = service.detect_anomalies("test.csv", "Confirmed")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)

    def test_detect_anomalies_different_metrics(self, service, mock_repo):
        """Test anomaly detection dengan berbagai metric"""
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            result = service.detect_anomalies("test.csv", metric)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, pd.DataFrame)

    def test_analyze_epidemic_waves(self, service, mock_repo):
        """Test service method untuk epidemic waves"""
        result = service.analyze_epidemic_waves("test.csv", "US")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)

    def test_analyze_epidemic_waves_different_countries(self, service, mock_repo):
        """Test epidemic waves untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            result = service.analyze_epidemic_waves("test.csv", country)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, pd.DataFrame)

    def test_calculate_reproduction_number(self, service, mock_repo):
        """Test service method untuk reproduction number"""
        result = service.calculate_reproduction_number("test.csv", "US")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)

    def test_calculate_reproduction_number_different_countries(self, service, mock_repo):
        """Test R_t calculation untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            result = service.calculate_reproduction_number("test.csv", country)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, pd.DataFrame)

    def test_perform_clustering(self, service, mock_repo):
        """Test service method untuk clustering"""
        result = service.perform_clustering("test.csv", n_clusters=3)
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, dict)
        assert "clusters" in result

    def test_perform_clustering_different_n_clusters(self, service, mock_repo):
        """Test clustering dengan berbagai n_clusters"""
        for n in [2, 3, 5]:
            result = service.perform_clustering("test.csv", n_clusters=n)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, dict)

    def test_build_correlation_network(self, service, mock_repo):
        """Test service method untuk correlation network"""
        result = service.build_correlation_network("test.csv", threshold=0.7)
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, dict)
        assert "nodes" in result

    def test_build_correlation_network_different_thresholds(self, service, mock_repo):
        """Test correlation network dengan berbagai threshold"""
        for threshold in [0.5, 0.7, 0.9]:
            result = service.build_correlation_network("test.csv", threshold=threshold)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, dict)

    def test_calculate_lag_correlation(self, service, mock_repo):
        """Test service method untuk lag correlation"""
        result = service.calculate_lag_correlation("test.csv", "US", "China")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)

    def test_calculate_lag_correlation_different_pairs(self, service, mock_repo):
        """Test lag correlation untuk berbagai pasangan negara"""
        country_pairs = [("US", "China"), ("Italy", "Brazil"), ("China", "India")]
        
        for country1, country2 in country_pairs:
            result = service.calculate_lag_correlation("test.csv", country1, country2)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(result, pd.DataFrame)

    def test_calculate_resilience(self, service, mock_repo):
        """Test service method untuk resilience index"""
        result = service.calculate_resilience("test.csv")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)

    def test_generate_anomaly_plot(self, service, mock_repo):
        """Test service method untuk generate anomaly plot"""
        fig = service.generate_anomaly_plot("test.csv", "Confirmed")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)

    def test_generate_anomaly_plot_different_metrics(self, service, mock_repo):
        """Test generate anomaly plot dengan berbagai metric"""
        for metric in ["Confirmed", "Deaths", "Recovered"]:
            fig = service.generate_anomaly_plot("test.csv", metric)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure to avoid TclError
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_generate_waves_plot(self, service, mock_repo):
        """Test service method untuk generate waves plot"""
        fig = service.generate_waves_plot("test.csv", "US")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)
        
        # Clean up figure
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_generate_waves_plot_different_countries(self, service, mock_repo):
        """Test generate waves plot untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            fig = service.generate_waves_plot("test.csv", country)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_generate_rt_plot(self, service, mock_repo):
        """Test service method untuk generate R_t plot"""
        fig = service.generate_rt_plot("test.csv", "US")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)
        
        # Clean up figure
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_generate_rt_plot_different_countries(self, service, mock_repo):
        """Test generate R_t plot untuk berbagai negara"""
        for country in ["US", "China", "Italy"]:
            fig = service.generate_rt_plot("test.csv", country)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_generate_cluster_plot(self, service, mock_repo):
        """Test service method untuk generate cluster plot"""
        fig = service.generate_cluster_plot("test.csv", n_clusters=3)
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)
        
        # Clean up figure
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_generate_cluster_plot_different_n_clusters(self, service, mock_repo):
        """Test generate cluster plot dengan berbagai n_clusters"""
        for n in [2, 3, 5]:
            fig = service.generate_cluster_plot("test.csv", n_clusters=n)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_generate_lag_correlation_plot(self, service, mock_repo):
        """Test service method untuk generate lag correlation plot"""
        fig = service.generate_lag_correlation_plot("test.csv", "US", "China")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)
        
        # Clean up figure
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_generate_lag_correlation_plot_different_pairs(self, service, mock_repo):
        """Test generate lag correlation plot untuk berbagai pasangan"""
        country_pairs = [("US", "China"), ("Italy", "Brazil"), ("China", "India")]
        
        for country1, country2 in country_pairs:
            fig = service.generate_lag_correlation_plot("test.csv", country1, country2)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_generate_resilience_plot(self, service, mock_repo):
        """Test service method untuk generate resilience plot"""
        fig = service.generate_resilience_plot("test.csv", top_n=10)
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(fig, Figure)
        
        # Clean up figure
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_generate_resilience_plot_different_top_n(self, service, mock_repo):
        """Test generate resilience plot dengan berbagai top_n"""
        for top_n in [5, 10, 15]:
            fig = service.generate_resilience_plot("test.csv", top_n=top_n)
            mock_repo.load_processed_data.assert_called_with("test.csv")
            assert isinstance(fig, Figure)
            
            # Clean up figure
            import matplotlib.pyplot as plt
            plt.close(fig)

    def test_service_file_not_found(self, service, mock_repo):
        """Test service ketika file tidak ditemukan"""
        mock_repo.load_processed_data.side_effect = FileNotFoundError("File not found")
        
        with pytest.raises(FileNotFoundError):
            service.detect_anomalies("nonexistent.csv", "Confirmed")

    def test_service_data_processing_error(self, service, mock_repo):
        """Test service ketika terjadi error dalam processing data"""
        mock_repo.load_processed_data.side_effect = Exception("Data processing error")
        
        with pytest.raises(Exception):
            service.detect_anomalies("corrupted.csv", "Confirmed")

    @patch('src.application.aggregators.advanced_analytics_aggregator.AdvancedAnalyticsAggregator.detect_anomalies_isolation_forest')
    def test_service_aggregator_integration(self, mock_aggregator, service, mock_repo):
        """Test integrasi service dengan aggregator"""
        mock_aggregator.return_value = pd.DataFrame({
            'Country/Region': ['Test'],
            'Confirmed': [1000],
            'IsAnomaly': [True]
        })
        
        result = service.detect_anomalies("test.csv", "Confirmed")
        
        mock_aggregator.assert_called_once()
        assert isinstance(result, pd.DataFrame)

    @patch('src.application.reports.advanced_visualization_generator.AdvancedVisualizationGenerator.generate_anomaly_detection_plot')
    def test_service_generator_integration(self, mock_generator, service, mock_repo):
        """Test integrasi service dengan generator"""
        mock_figure = MagicMock(spec=Figure)
        mock_generator.return_value = mock_figure
        
        fig = service.generate_anomaly_plot("test.csv", "Confirmed")
        
        mock_generator.assert_called_once()
        assert fig == mock_figure