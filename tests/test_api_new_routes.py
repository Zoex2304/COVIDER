# ===================================================================
# File: tests/test_api_new_routes.py
# (File tes baru untuk rute API, menggunakan dependency override)
# ===================================================================

import pytest
import pandas as pd
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from src.application.services.time_series_service import TimeSeriesService
from src.application.services.geographical_service import GeographicalService
from src.application.services.statistics_service import StatisticsService
from src.application.services.prediction_service import PredictionService
from src.domain.models import PredictionResult
from datetime import datetime

# client dan test_app fixture diambil dari conftest.py

# --- Mocks ---

@pytest.fixture
def mock_ts_service(mocker):
    service = mocker.MagicMock(spec=TimeSeriesService)
    service.get_global_timeline.return_value = pd.DataFrame({
        "ObservationDate": [datetime(2020, 1, 24)], "Confirmed": [157]
    })
    return service

@pytest.fixture
def mock_geo_service(mocker):
    service = mocker.MagicMock(spec=GeographicalService)
    service.get_countries_summary.return_value = pd.DataFrame({
        "Country/Region": ["China"], "Confirmed": [150]
    })
    return service

@pytest.fixture
def mock_stats_service(mocker):
    service = mocker.MagicMock(spec=StatisticsService)
    service.get_global_metrics.return_value = {
        "total_confirmed": 157, "as_of_date": "2020-01-24"
    }
    return service

@pytest.fixture
def mock_pred_service(mocker):
    service = mocker.MagicMock(spec=PredictionService)
    service.get_prediction.return_value = PredictionResult(
        country="US",
        historical_data=pd.Series([1, 2], index=[datetime(2020, 1, 23), datetime(2020, 1, 24)]),
        predicted_data=pd.Series([3, 4], index=[datetime(2020, 1, 25), datetime(2020, 1, 26)]),
        days_predicted=2
    )
    return service

# --- Tests ---

def test_get_global_timeline(client: TestClient, test_app, mock_ts_service):
    """Tes [GET] /api/v1/time-series/global"""
    from src.api.routes.time_series import get_service as get_ts_service
    test_app.dependency_overrides[get_ts_service] = lambda: mock_ts_service
    
    response = client.get("/api/v1/time-series/global")
    
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "success"
    assert len(json_data["data"]) == 1
    assert json_data["data"][0]["Confirmed"] == 157

def test_get_countries_summary(client: TestClient, test_app, mock_geo_service):
    """Tes [GET] /api/v1/geographical/countries-summary"""
    from src.api.routes.geographical import get_service as get_geo_service
    test_app.dependency_overrides[get_geo_service] = lambda: mock_geo_service
    
    response = client.get("/api/v1/geographical/countries-summary")
    
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "success"
    assert json_data["total_countries"] == 1
    assert json_data["data"][0]["Country/Region"] == "China"

def test_get_global_metrics(client: TestClient, test_app, mock_stats_service):
    """Tes [GET] /api/v1/statistics/global-metrics"""
    from src.api.routes.statistics import get_service as get_stats_service
    test_app.dependency_overrides[get_stats_service] = lambda: mock_stats_service
    
    response = client.get("/api/v1/statistics/global-metrics")
    
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "success"
    assert json_data["data"]["total_confirmed"] == 157

def test_get_kpis(client: TestClient, test_app, mock_stats_service):
    """Tes [GET] /api/v1/dashboard/kpis"""
    # Rute ini memanggil StatisticsService di dalam bodynya
    with patch("src.api.routes.dashboard.StatisticsService") as MockStatsService:
        MockStatsService.return_value = mock_stats_service
        
        response = client.get("/api/v1/dashboard/kpis")
        
        assert response.status_code == 200
        json_data = response.json()
        assert json_data["status"] == "success"
        assert len(json_data["kpis"]) > 0
        assert json_data["kpis"][0]["label"] == "Total Confirmed"

def test_get_country_prediction(client: TestClient, test_app, mock_pred_service):
    """Tes [GET] /api/v1/predictions/country/{country_name}"""
    from src.api.routes.predictions import get_prediction_service
    test_app.dependency_overrides[get_prediction_service] = lambda: mock_pred_service
    
    response = client.get("/api/v1/predictions/country/US?days=2&format=json")
    
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "success"
    assert json_data["country"] == "US"
    assert len(json_data["predictions"]) == 2