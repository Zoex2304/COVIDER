# ===================================================================
# File: tests/test_api_new_routes.py
# (Final solution - patches at the container instance level)
# ===================================================================

import pytest
import pandas as pd
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from datetime import datetime

# ==================== FIXTURES ====================

@pytest.fixture
def mock_ts_service(mocker):
    """Mock TimeSeriesService with proper return values."""
    service = mocker.MagicMock()
    
    mock_data = pd.DataFrame({
        "ObservationDate": [datetime(2020, 1, 24)],
        "Confirmed": [157],
        "Deaths": [3],
        "Recovered": [10],
        "Active": [144]
    })
    
    service.get_global_timeline.return_value = mock_data
    return service


@pytest.fixture
def mock_geo_service(mocker):
    """Mock GeographicalService with proper return values."""
    service = mocker.MagicMock()
    
    mock_data = pd.DataFrame({
        "Country/Region": ["China"],
        "Confirmed": [150],
        "Deaths": [3],
        "Recovered": [10],
        "Active": [137]
    })
    
    service.get_countries_summary.return_value = mock_data
    return service


@pytest.fixture
def mock_stats_service(mocker):
    """Mock StatisticsService with proper return values."""
    service = mocker.MagicMock()
    
    # Complete metrics structure for dashboard
    mock_metrics = {
        "total_confirmed": 157,
        "total_deaths": 3,
        "total_recovered": 10,
        "total_active": 144,
        "global_cfr": 1.91,  # Added for dashboard
        "global_recovery_rate": 6.37,  # Added for dashboard
        "as_of_date": "2020-01-24"
    }
    
    service.get_global_metrics.return_value = mock_metrics
    return service


@pytest.fixture
def mock_pred_service(mocker):
    """Mock PredictionService with proper return values."""
    from src.domain.models import PredictionResult
    
    service = mocker.MagicMock()
    
    historical_series = pd.Series(
        [1, 2],
        index=[datetime(2020, 1, 23), datetime(2020, 1, 24)]
    )
    
    predicted_series = pd.Series(
        [3, 4],
        index=[datetime(2020, 1, 25), datetime(2020, 1, 26)]
    )
    
    mock_result = PredictionResult(
        country="US",
        historical_data=historical_series,
        predicted_data=predicted_series,
        days_predicted=2
    )
    
    service.get_prediction.return_value = mock_result
    return service

# ==================== TESTS ====================

def test_get_global_timeline(client, mock_ts_service):
    """Test [GET] /api/v1/time-series/global endpoint."""
    
    # Patch at the deepest level - the container's cached instance
    with patch.object(
        type(client.app.state),
        '__getattr__',
        side_effect=lambda self, name: None
    ):
        # Patch the container method that creates the service
        with patch('src.infrastructure.di.container.DependencyContainer.get_time_series_service') as mock_get:
            mock_get.return_value = mock_ts_service
            
            response = client.get("/api/v1/time-series/global")
            
            assert response.status_code == 200
            json_data = response.json()
            
            assert json_data["status"] == "success"
            assert len(json_data["data"]) == 1
            assert json_data["data"][0]["Confirmed"] == 157
            
            mock_ts_service.get_global_timeline.assert_called_once_with("covid_19_processed.csv")


def test_get_countries_summary(client, mock_geo_service):
    """Test [GET] /api/v1/geographical/countries-summary endpoint."""
    
    with patch('src.infrastructure.di.container.DependencyContainer.get_geographical_service') as mock_get:
        mock_get.return_value = mock_geo_service
        
        response = client.get("/api/v1/geographical/countries-summary")
        
        assert response.status_code == 200
        json_data = response.json()
        
        assert json_data["status"] == "success"
        assert json_data["total_countries"] == 1
        assert json_data["data"][0]["Country/Region"] == "China"
        
        mock_geo_service.get_countries_summary.assert_called_once_with("covid_19_processed.csv")


def test_get_global_metrics(client, mock_stats_service):
    """Test [GET] /api/v1/statistics/global-metrics endpoint."""
    
    with patch('src.infrastructure.di.container.DependencyContainer.get_statistics_service') as mock_get:
        mock_get.return_value = mock_stats_service
        
        response = client.get("/api/v1/statistics/global-metrics")
        
        assert response.status_code == 200
        json_data = response.json()
        
        assert json_data["status"] == "success"
        assert json_data["data"]["total_confirmed"] == 157
        
        mock_stats_service.get_global_metrics.assert_called_once_with("covid_19_processed.csv")


def test_get_kpis(client, mock_stats_service):
    """Test [GET] /api/v1/dashboard/kpis endpoint."""
    
    with patch('src.infrastructure.di.container.DependencyContainer.get_statistics_service') as mock_get:
        mock_get.return_value = mock_stats_service
        
        response = client.get("/api/v1/dashboard/kpis")
        
        assert response.status_code == 200
        json_data = response.json()
        
        assert json_data["status"] == "success"
        assert len(json_data["kpis"]) > 0
        assert json_data["kpis"][0]["label"] == "Total Confirmed"
        assert json_data["kpis"][0]["value"] == 157


def test_get_country_prediction(client, mock_pred_service):
    """Test [GET] /api/v1/predictions/country/{country_name} endpoint."""
    
    with patch('src.infrastructure.di.container.DependencyContainer.get_prediction_service') as mock_get:
        mock_get.return_value = mock_pred_service
        
        response = client.get("/api/v1/predictions/country/US?days=2&format=json")
        
        assert response.status_code == 200
        json_data = response.json()
        
        assert json_data["status"] == "success"
        assert json_data["country"] == "US"
        assert json_data["days_predicted"] == 2
        assert "predictions" in json_data
        assert json_data["last_actual_value"] == 2
        
        mock_pred_service.get_prediction.assert_called_once_with(
            "covid_19_processed.csv",
            "US",
            2
        )