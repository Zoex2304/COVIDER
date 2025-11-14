# File: tests/test_aggregators.py

import pytest
import pandas as pd
from datetime import datetime
from src.application.aggregators.global_aggregator import GlobalCovidAggregator
from src.domain.models import GlobalSummary


@pytest.fixture
def aggregator():
    """Fixture providing aggregator instance."""
    return GlobalCovidAggregator()


@pytest.fixture
def sample_processed_data():
    """Fixture providing sample processed data."""
    return pd.DataFrame({
        'ObservationDate': [
            pd.to_datetime('2020-01-22'),
            pd.to_datetime('2020-01-23'),
            pd.to_datetime('2020-01-23'),
        ],
        'Country/Region': ['China', 'China', 'US'],
        'Confirmed': [10, 20, 5],
        'Deaths': [0, 1, 0],
        'Recovered': [0, 2, 0]
    })


class TestGlobalCovidAggregator:
    """Test suite for global COVID aggregator."""
    
    def test_aggregates_correctly(self, aggregator, sample_processed_data):
        """Test that aggregation produces correct totals."""
        result = aggregator.aggregate_global(sample_processed_data)
        
        # Should use latest per country: China=20+1+2, US=5+0+0
        assert result.total_confirmed == 25
        assert result.total_deaths == 1
        assert result.total_recovered == 2
    
    def test_uses_latest_per_country(self, aggregator):
        """Test that only latest observation per country is used."""
        data = pd.DataFrame({
            'ObservationDate': [
                pd.to_datetime('2020-01-22'),
                pd.to_datetime('2020-01-23'),  # Latest for China
            ],
            'Country/Region': ['China', 'China'],
            'Confirmed': [10, 20],
            'Deaths': [0, 1],
            'Recovered': [0, 2]
        })
        
        result = aggregator.aggregate_global(data)
        
        # Should only use second row (latest)
        assert result.total_confirmed == 20
        assert result.total_deaths == 1
        assert result.total_recovered == 2
    
    def test_returns_global_summary(self, aggregator, sample_processed_data):
        """Test that result is a GlobalSummary instance."""
        result = aggregator.aggregate_global(sample_processed_data)
        assert isinstance(result, GlobalSummary)
    
    def test_sets_correct_date(self, aggregator, sample_processed_data):
        """Test that as_of_date is set to most recent observation."""
        result = aggregator.aggregate_global(sample_processed_data)
        assert result.as_of_date == pd.to_datetime('2020-01-23')
    
    def test_raises_error_missing_country_column(self, aggregator):
        """Test that missing Country/Region column raises error."""
        data = pd.DataFrame({
            'ObservationDate': [pd.to_datetime('2020-01-22')],
            'Confirmed': [10]
        })
        
        with pytest.raises(ValueError, match="Country/Region"):
            aggregator.aggregate_global(data)
    
    def test_raises_error_missing_date_column(self, aggregator):
        """Test that missing ObservationDate column raises error."""
        data = pd.DataFrame({
            'Country/Region': ['China'],
            'Confirmed': [10]
        })
        
        with pytest.raises(ValueError, match="ObservationDate"):
            aggregator.aggregate_global(data)