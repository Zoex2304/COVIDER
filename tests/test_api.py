# File: tests/test_api.py

import pytest
from pathlib import Path
from unittest.mock import MagicMock
from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient):
    """Test root endpoint returns welcome message."""
    response = client.get("/")
    assert response.status_code == 200
    # Update expected response to match actual API response
    assert response.json() == {
        "message": "Selamat datang di COVID-19 Data Processing API",
        "version": "2.0.0",
        "status": "operational",
    }


def test_process_raw_data_endpoint_success(client: TestClient, test_app):
    """
    Test successful data processing endpoint.

    Uses FastAPI's dependency override mechanism.
    """
    from api.routes.analysis import get_processing_service
    
    # Create mock service
    mock_service = MagicMock()
    mock_service.process_raw_data.return_value = Path("/fake/processed.csv")

    # Override the dependency in FastAPI
    test_app.dependency_overrides[get_processing_service] = lambda: mock_service

    # Call endpoint
    response = client.post("/api/v1/analysis/process-raw-data")

    # Verify response
    assert response.status_code == 201
    assert "processed_file_path" in response.json()
    assert "processed.csv" in response.json()["processed_file_path"]

    # Verify service was called correctly
    mock_service.process_raw_data.assert_called_once_with(
        source_id="covid_19_data.csv", target_id="covid_19_processed.csv"
    )


def test_process_raw_data_endpoint_file_not_found(client: TestClient, test_app):
    """Test endpoint handles FileNotFoundError correctly."""
    from api.routes.analysis import get_processing_service
    
    mock_service = MagicMock()
    mock_service.process_raw_data.side_effect = FileNotFoundError("File not found")

    test_app.dependency_overrides[get_processing_service] = lambda: mock_service

    response = client.post("/api/v1/analysis/process-raw-data")

    assert response.status_code == 404
    assert "File not found" in response.json()["detail"]


def test_process_raw_data_endpoint_invalid_data(client: TestClient, test_app):
    """Test endpoint handles ValueError correctly."""
    from api.routes.analysis import get_processing_service
    
    mock_service = MagicMock()
    mock_service.process_raw_data.side_effect = ValueError("Invalid data")

    test_app.dependency_overrides[get_processing_service] = lambda: mock_service

    response = client.post("/api/v1/analysis/process-raw-data")

    assert response.status_code == 422
    assert "Invalid data" in response.json()["detail"]


def test_global_report_image_endpoint_success(client: TestClient, test_app, mocker):
    """
    Test successful report generation endpoint.

    Properly mocks file system checks.
    """
    from api.routes.analysis import get_reporting_service
    import io
    
    # Create mock service
    mock_service = MagicMock()
    fake_path = Path("/fake/report.png")
    mock_service.generate_global_report.return_value = fake_path

    # Override the dependency
    test_app.dependency_overrides[get_reporting_service] = lambda: mock_service

    # Patch Path.exists to return True
    mocker.patch.object(Path, "exists", return_value=True)

    # Patch os.stat for FileResponse
    import stat

    mock_stat = MagicMock()
    mock_stat.st_mtime = 123456789
    mock_stat.st_size = 9999
    mock_stat.st_mode = stat.S_IFREG
    mocker.patch("os.stat", return_value=mock_stat)
    
    # Mock file opening for FileResponse (critical for Windows paths)
    fake_file_content = b"fake image data"
    mock_file = io.BytesIO(fake_file_content)
    mocker.patch("anyio.open_file", return_value=mocker.AsyncMock(
        __aenter__=mocker.AsyncMock(return_value=mock_file),
        __aexit__=mocker.AsyncMock()
    ))

    # Call endpoint
    response = client.get("/api/v1/analysis/global-report-image")

    # Verify response
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify service was called correctly
    mock_service.generate_global_report.assert_called_once_with(
        data_id="covid_19_processed.csv", report_id="global_summary_report.png"
    )


def test_global_report_image_endpoint_data_not_found(client: TestClient, test_app):
    """Test endpoint handles missing processed data correctly."""
    from api.routes.analysis import get_reporting_service
    
    mock_service = MagicMock()
    mock_service.generate_global_report.side_effect = FileNotFoundError(
        "Processed data not found"
    )

    test_app.dependency_overrides[get_reporting_service] = lambda: mock_service

    response = client.get("/api/v1/analysis/global-report-image")

    assert response.status_code == 404
    assert "Processed data not found" in response.json()["detail"]