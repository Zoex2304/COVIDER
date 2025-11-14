# File: tests/test_services.py

import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import MagicMock
from matplotlib.figure import Figure
from src.application.services.data_processing_service import CovidDataProcessingService
from src.application.services.reporting_service import CovidReportingService
from src.domain.models import GlobalSummary
from datetime import datetime


@pytest.fixture
def sample_raw_data():
    """Sample raw DataFrame."""
    return pd.DataFrame({
        'SNo': [1, 2],
        'ObservationDate': ['01/22/2020', '01/23/2020'],
        'Country/Region': ['China', 'US'],
        'Confirmed': [10, 5],
        'Deaths': [0, 0],
        'Recovered': [0, 0]
    })


@pytest.fixture
def sample_processed_data():
    """Sample processed DataFrame with proper datetime types."""
    return pd.DataFrame({
        'ObservationDate': [
            pd.to_datetime('2020-01-22'),
            pd.to_datetime('2020-01-23')
        ],
        'Last Update': [
            pd.to_datetime('2020-01-22 17:00:00'),
            pd.to_datetime('2020-01-23 17:00:00')
        ],
        'Country/Region': ['China', 'US'],
        'Province/State': ['Anhui', 'Unknown'],
        'Confirmed': [10, 5],
        'Deaths': [0, 0],
        'Recovered': [0, 0]
    })


@pytest.fixture
def sample_summary():
    """Sample GlobalSummary."""
    return GlobalSummary(
        total_confirmed=15,
        total_deaths=0,
        total_recovered=0,
        as_of_date=datetime(2020, 1, 23)
    )


class TestCovidDataProcessingService:
    """Test suite for data processing service."""
    
    def test_process_raw_data_success(
        self,
        sample_raw_data,
        sample_processed_data
    ):
        """Test successful processing workflow."""
        # Create mocks
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_transformer = MagicMock()
        
        # Setup mock behaviors
        mock_source_repo.load_raw_data.return_value = sample_raw_data
        mock_transformer.transform.return_value = sample_processed_data
        mock_persistence_repo.save_processed_data.return_value = Path("/fake/output.csv")
        
        # Create service with mocks
        service = CovidDataProcessingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            transformer=mock_transformer
        )
        
        # Execute
        result = service.process_raw_data("input.csv", "output.csv")
        
        # Verify orchestration
        mock_source_repo.load_raw_data.assert_called_once_with("input.csv")
        mock_transformer.transform.assert_called_once()
        mock_persistence_repo.save_processed_data.assert_called_once_with(
            sample_processed_data,
            "output.csv"
        )
        
        # Verify result
        assert result == Path("/fake/output.csv")
    
    def test_process_raw_data_empty_input(self):
        """Test handling of empty raw data."""
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_transformer = MagicMock()
        
        # Return empty DataFrame
        mock_source_repo.load_raw_data.return_value = pd.DataFrame()
        
        service = CovidDataProcessingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            transformer=mock_transformer
        )
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="raw data is empty"):
            service.process_raw_data("input.csv", "output.csv")
        
        # Transformer should not be called
        mock_transformer.transform.assert_not_called()
    
    def test_process_raw_data_empty_output(self, sample_raw_data):
        """Test handling of empty transformed data."""
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_transformer = MagicMock()
        
        mock_source_repo.load_raw_data.return_value = sample_raw_data
        # Transformer returns empty DataFrame
        mock_transformer.transform.return_value = pd.DataFrame()
        
        service = CovidDataProcessingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            transformer=mock_transformer
        )
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="processed data is empty"):
            service.process_raw_data("input.csv", "output.csv")
        
        # Persistence should not be called
        mock_persistence_repo.save_processed_data.assert_not_called()


class TestCovidReportingService:
    """Test suite for reporting service."""
    
    def test_generate_global_report_success(
        self,
        sample_processed_data,
        sample_summary
    ):
        """Test successful report generation workflow."""
        # Create mocks
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_aggregator = MagicMock()
        mock_generator = MagicMock()
        
        # Setup mock behaviors
        mock_source_repo.load_processed_data.return_value = sample_processed_data
        mock_aggregator.aggregate_global.return_value = sample_summary
        mock_figure = MagicMock(spec=Figure)
        mock_generator.generate.return_value = mock_figure
        mock_persistence_repo.save_report_image.return_value = Path("/fake/report.png")
        
        # Create service
        service = CovidReportingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            aggregator=mock_aggregator,
            report_generator=mock_generator
        )
        
        # Execute
        result = service.generate_global_report("data.csv", "report.png")
        
        # Verify orchestration
        mock_source_repo.load_processed_data.assert_called_once_with("data.csv")
        mock_aggregator.aggregate_global.assert_called_once()
        mock_generator.generate.assert_called_once_with(sample_summary)
        mock_persistence_repo.save_report_image.assert_called_once_with(
            mock_figure,
            "report.png"
        )
        
        # Verify result
        assert result == Path("/fake/report.png")
    
    def test_generate_global_report_empty_data(self):
        """Test handling of empty processed data."""
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_aggregator = MagicMock()
        mock_generator = MagicMock()
        
        # Return empty DataFrame
        mock_source_repo.load_processed_data.return_value = pd.DataFrame()
        
        service = CovidReportingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            aggregator=mock_aggregator,
            report_generator=mock_generator
        )
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="Processed data is empty"):
            service.generate_global_report("data.csv", "report.png")
        
        # Aggregator should not be called
        mock_aggregator.aggregate_global.assert_not_called()
    
    def test_generate_global_report_parses_dates(self):
        """Test that service properly parses date columns."""
        mock_source_repo = MagicMock()
        mock_persistence_repo = MagicMock()
        mock_aggregator = MagicMock()
        mock_generator = MagicMock()
        
        # Data with string dates (simulating CSV load)
        data_with_string_dates = pd.DataFrame({
            'ObservationDate': ['2020-01-22', '2020-01-23'],
            'Last Update': ['2020-01-22 17:00:00', '2020-01-23 17:00:00'],
            'Country/Region': ['China', 'US'],
            'Confirmed': [10, 5],
            'Deaths': [0, 0],
            'Recovered': [0, 0]
        })
        
        mock_source_repo.load_processed_data.return_value = data_with_string_dates
        mock_aggregator.aggregate_global.return_value = GlobalSummary(
            total_confirmed=15,
            total_deaths=0,
            total_recovered=0,
            as_of_date=datetime(2020, 1, 23)
        )
        mock_generator.generate.return_value = MagicMock(spec=Figure)
        mock_persistence_repo.save_report_image.return_value = Path("/fake/report.png")
        
        service = CovidReportingService(
            source_repository=mock_source_repo,
            persistence_repository=mock_persistence_repo,
            aggregator=mock_aggregator,
            report_generator=mock_generator
        )
        
        # Execute
        service.generate_global_report("data.csv", "report.png")
        
        # Verify aggregator received data with parsed dates
        call_args = mock_aggregator.aggregate_global.call_args[0][0]
        assert pd.api.types.is_datetime64_any_dtype(call_args['ObservationDate'])
        assert pd.api.types.is_datetime64_any_dtype(call_args['Last Update'])