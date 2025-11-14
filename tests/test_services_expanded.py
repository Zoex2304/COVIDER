# ===================================================================
# File: tests/test_services_expanded.py
# (File tes baru untuk service layer, menggunakan mocking)
# ===================================================================

import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
from src.application.services.time_series_service import TimeSeriesService
from src.application.services.geographical_service import GeographicalService
from src.application.services.statistics_service import StatisticsService
from src.application.services.prediction_service import PredictionService
from src.domain.repositories import DataSourceRepository
from src.domain.models import PredictionResult

# sample_processed_data fixture diambil dari conftest.py

@pytest.fixture
def mock_repo(mocker, sample_processed_data):
    """Mock DataSourceRepository."""
    repo = mocker.MagicMock(spec=DataSourceRepository)
    repo.load_processed_data.return_value = sample_processed_data
    return repo

class TestTimeSeriesService:

    def test_get_global_timeline(self, mock_repo, sample_processed_data):
        service = TimeSeriesService(mock_repo)
        result = service.get_global_timeline("test.csv")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert len(result) == 3 # 3 hari unik
        assert result.iloc[-1]["Confirmed"] == 157 # Total 24 Jan

class TestGeographicalService:

    def test_get_countries_summary(self, mock_repo):
        service = GeographicalService(mock_repo)
        result = service.get_countries_summary("test.csv")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert len(result) == 3 # 3 negara unik
        assert result.iloc[0]["Country/Region"] == "China" # Sorted by Confirmed

    def test_get_country_details(self, mock_repo):
        service = GeographicalService(mock_repo)
        result = service.get_country_details("test.csv", "US")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert result["country"] == "US"
        assert result["confirmed"] == 2 # Data terbaru US

    def test_get_country_details_not_found(self, mock_repo):
        service = GeographicalService(mock_repo)
        
        with pytest.raises(ValueError, match="No data found for country: Wakanda"):
            service.get_country_details("test.csv", "Wakanda")

class TestStatisticsService:

    def test_get_global_metrics(self, mock_repo):
        service = StatisticsService(mock_repo)
        result = service.get_global_metrics("test.csv")
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert result["total_confirmed"] == 157
        assert result["as_of_date"] == "2020-01-24"

class TestPredictionService:

    def test_get_prediction(self, mock_repo):
        service = PredictionService(mock_repo)
        result = service.get_prediction("test.csv", "US", days_to_predict=5)
        
        mock_repo.load_processed_data.assert_called_once_with("test.csv")
        assert isinstance(result, PredictionResult)
        assert result.country == "US"
        assert len(result.predicted_data) == 5 # 5 hari prediksi
        assert result.historical_data.iloc[-1] == 2 # Nilai terakhir US