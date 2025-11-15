# ===================================================================
# File: tests/test_advanced_analytics_api.py (FIXED)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock, patch, Mock
from fastapi.testclient import TestClient
from io import BytesIO
from pathlib import Path


class TestAdvancedAnalyticsAPI:

    def test_get_anomalies_json(self, client, test_app):
        """Test API endpoint untuk anomalies (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_anomaly_data = pd.DataFrame({
            'Country/Region': ['Outlier1', 'Outlier2'],
            'Confirmed': [5000, 200000],
            'IsAnomaly': [True, True]
        })
        mock_service.detect_anomalies.return_value = mock_anomaly_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/anomalies?metric=Confirmed&format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["metric"] == "Confirmed"
            assert "anomalies" in json_data
            assert "total_anomalies" in json_data

    def test_get_anomalies_different_metrics(self, client, test_app):
        """Test anomalies endpoint dengan berbagai metric"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_anomaly_data = pd.DataFrame({
            'Country/Region': ['Outlier'],
            'Confirmed': [5000],
            'IsAnomaly': [True]
        })
        mock_service.detect_anomalies.return_value = mock_anomaly_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            for metric in ["Confirmed", "Deaths", "Recovered"]:
                response = client.get(f"/api/v1/advanced-analytics/anomalies?metric={metric}&format=json")
                assert response.status_code == 200
                json_data = response.json()
                assert json_data["metric"] == metric

    def test_get_anomalies_chart(self, client, test_app):
        """Test API endpoint untuk anomalies (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_anomaly_plot.return_value = mock_figure
        
        # Create a temporary file to mock
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/anomalies?metric=Confirmed&format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_anomaly_plot.assert_called_once_with("covid_19_processed.csv", "Confirmed")
        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)

    def test_get_epidemic_waves_json(self, client, test_app):
        """Test API endpoint untuk epidemic waves (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_wave_data = pd.DataFrame({
            'Date': ['2020-01-01', '2020-02-01'],
            'IsPeak': [False, True],
            'IsTrough': [True, False]
        })
        mock_service.analyze_epidemic_waves.return_value = mock_wave_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/epidemic-waves/US?format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["country"] == "US"
            assert "num_waves" in json_data
            assert "peaks" in json_data
            assert "troughs" in json_data

    def test_get_epidemic_waves_chart(self, client, test_app):
        """Test API endpoint untuk epidemic waves (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_waves_plot.return_value = mock_figure
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/epidemic-waves/US?format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_waves_plot.assert_called_once_with("covid_19_processed.csv", "US")
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_get_reproduction_number_json(self, client, test_app):
        """Test API endpoint untuk reproduction number (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_rt_data = pd.DataFrame({
            'Date': ['2020-01-01', '2020-01-02'],
            'R_t_Smoothed': [1.2, 0.8]
        })
        mock_service.calculate_reproduction_number.return_value = mock_rt_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/reproduction-number/US?format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["country"] == "US"
            assert "current_rt" in json_data
            assert "status_text" in json_data
            assert "timeline" in json_data

    def test_get_reproduction_number_chart(self, client, test_app):
        """Test API endpoint untuk reproduction number (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_rt_plot.return_value = mock_figure
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/reproduction-number/US?format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_rt_plot.assert_called_once_with("covid_19_processed.csv", "US")
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_get_clustering_json(self, client, test_app):
        """Test API endpoint untuk clustering (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_cluster_data = {
            "clusters": [
                {"cluster_id": 0, "num_countries": 2, "avg_confirmed": 75000.0},
                {"cluster_id": 1, "num_countries": 3, "avg_confirmed": 40000.0}
            ],
            "inertia": 123.45
        }
        mock_service.perform_clustering.return_value = mock_cluster_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/clustering?n_clusters=2&format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["n_clusters"] == 2
            assert "clusters" in json_data
            assert "inertia" in json_data

    def test_get_clustering_chart(self, client, test_app):
        """Test API endpoint untuk clustering (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_cluster_plot.return_value = mock_figure
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/clustering?n_clusters=3&format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_cluster_plot.assert_called_once_with("covid_19_processed.csv", 3)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_get_correlation_network(self, client, test_app):
        """Test API endpoint untuk correlation network"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_network = {
            "nodes": [{"id": "US", "cases": 100000, "degree": 3}],
            "edges": [{"source": "US", "target": "China", "weight": 0.8}],
            "threshold": 0.7
        }
        mock_service.build_correlation_network.return_value = mock_network
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/correlation-network?threshold=0.7")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["threshold"] == 0.7
            assert "network" in json_data
            assert "num_nodes" in json_data
            assert "num_edges" in json_data

    def test_get_lag_correlation_json(self, client, test_app):
        """Test API endpoint untuk lag correlation (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_lag_data = pd.DataFrame({
            'Lag': [-1, 0, 1],
            'Correlation': [0.5, 0.8, 0.3]
        })
        mock_service.calculate_lag_correlation.return_value = mock_lag_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/lag-correlation?country1=US&country2=China&format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert json_data["country1"] == "US"
            assert json_data["country2"] == "China"
            assert "max_correlation" in json_data
            assert "optimal_lag_days" in json_data
            assert "lag_data" in json_data

    def test_get_lag_correlation_chart(self, client, test_app):
        """Test API endpoint untuk lag correlation (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_lag_correlation_plot.return_value = mock_figure
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/lag-correlation?country1=US&country2=China&format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_lag_correlation_plot.assert_called_once_with(
                        "covid_19_processed.csv", "US", "China"
                    )
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_get_resilience_json(self, client, test_app):
        """Test API endpoint untuk resilience (JSON format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_resilience_data = pd.DataFrame({
            'Country/Region': ['NZ', 'AU', 'TW', 'SG', 'KR'],
            'ResilienceIndex': [95.0, 92.5, 90.0, 88.0, 85.0]
        })
        mock_service.calculate_resilience.return_value = mock_resilience_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/resilience?top_n=5&format=json")
            
            assert response.status_code == 200
            json_data = response.json()
            assert json_data["status"] == "success"
            assert "top_countries" in json_data
            assert "bottom_countries" in json_data

    def test_get_resilience_chart(self, client, test_app):
        """Test API endpoint untuk resilience (chart format)"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_figure = MagicMock()
        mock_service.generate_resilience_plot.return_value = mock_figure
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.png', delete=False) as tmp_file:
            tmp_file.write(b'fake image data')
            tmp_path = tmp_file.name
        
        try:
            mock_persistence_repo = MagicMock()
            mock_persistence_repo.save_report_image.return_value = tmp_path
            
            with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
                mock_get_service.return_value = mock_service
                
                with patch.object(DependencyContainer, 'get_persistence_repository') as mock_get_repo:
                    mock_get_repo.return_value = mock_persistence_repo
                    
                    response = client.get("/api/v1/advanced-analytics/resilience?top_n=10&format=chart")
                    
                    assert response.status_code == 200
                    assert response.headers['content-type'] == 'image/png'
                    mock_service.generate_resilience_plot.assert_called_once_with("covid_19_processed.csv", 10)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_api_error_handling(self, client, test_app):
        """Test error handling di API endpoints"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        mock_service.detect_anomalies.side_effect = Exception("Test error")
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            response = client.get("/api/v1/advanced-analytics/anomalies?metric=Confirmed")
            
            assert response.status_code == 500
            json_data = response.json()
            assert "detail" in json_data

    def test_api_validation_errors(self, client):
        """Test validation errors di API endpoints"""
        # Test invalid n_clusters
        response = client.get("/api/v1/advanced-analytics/clustering?n_clusters=1")  # Below minimum
        assert response.status_code == 422
        
        # Test invalid threshold
        response = client.get("/api/v1/advanced-analytics/correlation-network?threshold=1.5")  # Above maximum
        assert response.status_code == 422
        
        # Test missing required parameters
        response = client.get("/api/v1/advanced-analytics/lag-correlation?country1=US")  # Missing country2
        assert response.status_code == 422

    def test_api_default_parameters(self, client, test_app):
        """Test API endpoints dengan parameter default"""
        from src.infrastructure.di.container import DependencyContainer
        
        mock_service = MagicMock()
        # FIX: Return DataFrame with IsAnomaly column instead of empty DataFrame
        mock_anomaly_data = pd.DataFrame({
            'Country/Region': ['Country1', 'Country2'],
            'Confirmed': [1000, 2000],
            'IsAnomaly': [False, False]
        })
        mock_service.detect_anomalies.return_value = mock_anomaly_data
        
        with patch.object(DependencyContainer, 'get_advanced_analytics_service') as mock_get_service:
            mock_get_service.return_value = mock_service
            
            # Test tanpa parameter (should use defaults)
            response = client.get("/api/v1/advanced-analytics/anomalies")
            assert response.status_code == 200
            
            # Verify default parameters digunakan
            mock_service.detect_anomalies.assert_called_with("covid_19_processed.csv", "Confirmed")