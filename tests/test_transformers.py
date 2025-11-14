# ===================================================================
# File: tests/test_transformers.py
# (Complete fixed version with correct expectations)
# ===================================================================

import pytest
import pandas as pd
import numpy as np
from src.application.transformers.covid_data_transformer import CovidDataTransformer, TimeSeriesTransformer
from datetime import datetime

# ==================== FIXTURES ====================

@pytest.fixture(scope="module")
def transformer():
    return CovidDataTransformer()

@pytest.fixture(scope="module")
def ts_transformer():
    return TimeSeriesTransformer()

@pytest.fixture(scope="module")
def sample_raw_data():
    """Sample raw data for testing."""
    return pd.DataFrame({
        "SNo": [1, 2, 3, 4, 5, 6, 7],
        "ObservationDate": [
            "01/22/2020", "01/22/2020", "01/23/2020", 
            "01/23/2020", "01/24/2020", "01/24/2020", "01/24/2020"
        ],
        "Province/State": ["Anhui", "Beijing", "Anhui", "Beijing", "Anhui", "Italy", "US"],
        "Country/Region": [
            "Mainland China", "Mainland China", "Mainland China", 
            "Mainland China", "Mainland China", "Italy", "US"
        ],
        "Last Update": [
            "1/22/2020 17:00", "1/22/2020 17:00", "1/23/2020 17:00",
            "1/23/2020 17:00", "1/24/2020 17:00", "1/24/2020 17:00", "1/24/2020 17:00"
        ],
        "Confirmed": [1.0, 14.0, 9.0, 120.0, 150.0, 5.0, 2.0],
        "Deaths": [0.0, 0.0, 0.0, 4.0, 5.0, 1.0, 0.0],
        "Recovered": [0.0, 0.0, 0.0, 17.0, 21.0, 0.0, 1.0],
    })

@pytest.fixture(scope="module")
def transformed_data(transformer, sample_raw_data):
    """Data yang sudah ditransformasi oleh pipeline utama."""
    return transformer.transform(sample_raw_data.copy())

# ==================== TESTS: CovidDataTransformer ====================

class TestCovidDataTransformer:

    def test_transform_pipeline(self, transformed_data, sample_raw_data):
        """Test main transformation pipeline."""
        assert len(transformed_data) == len(sample_raw_data)  # 7 rows
        assert "SNo" not in transformed_data.columns
        assert "Year" in transformed_data.columns
        assert "Active" in transformed_data.columns
        assert "CFR" in transformed_data.columns
        assert pd.api.types.is_datetime64_any_dtype(transformed_data["ObservationDate"])

    def test_add_temporal_features(self, transformed_data):
        """Test temporal features are added correctly."""
        assert "Year" in transformed_data.columns
        assert transformed_data["Year"].iloc[0] == 2020
        assert transformed_data["DayOfWeek"].iloc[0] == 2  # Wednesday

    def test_calculate_derived_metrics(self, transformed_data):
        """
        Test derived metrics calculation (Active, CFR).
        
        After transformation and sorting, data order is:
        0: Anhui, Jan 22 - Conf=1, Deaths=0, Recovered=0
        1: Beijing, Jan 22 - Conf=14, Deaths=0, Recovered=0
        2: Anhui, Jan 23 - Conf=9, Deaths=0, Recovered=0
        3: Beijing, Jan 23 - Conf=120, Deaths=4, Recovered=17
        4: Anhui, Jan 24 - Conf=150, Deaths=5, Recovered=21
        5: Italy, Jan 24 - Conf=5, Deaths=1, Recovered=0
        6: US, Jan 24 - Conf=2, Deaths=0, Recovered=1
        """
        # Row 0: Anhui, Jan 22
        # Active = 1 - 0 - 0 = 1
        assert transformed_data["Active"].iloc[0] == 1
        
        # Row 2: Anhui, Jan 23
        # Active = 9 - 0 - 0 = 9
        assert transformed_data["Active"].iloc[2] == 9
        
        # Row 4: Anhui, Jan 24
        # Active = 150 - 5 - 21 = 124
        assert transformed_data["Active"].iloc[4] == 124
        
        # Verify Active is non-negative for all rows
        assert (transformed_data["Active"] >= 0).all()
        
        # Verify CFR exists and is calculated
        assert "CFR" in transformed_data.columns
        assert (transformed_data["CFR"] >= 0).all()
        
        # Verify RecoveryRate exists and is in valid range
        assert "RecoveryRate" in transformed_data.columns
        assert (transformed_data["RecoveryRate"] >= 0).all()
        assert (transformed_data["RecoveryRate"] <= 100).all()

    def test_active_cases_non_negative(self, transformer):
        """Test active cases are clipped to zero when negative."""
        data = pd.DataFrame({
            "ObservationDate": ["01/22/2020"],
            "Country/Region": ["Testland"],
            "Confirmed": [10], 
            "Deaths": [5], 
            "Recovered": [10]  # 10 - 5 - 10 = -5
        })
        result = transformer.transform(data)
        assert result["Active"].iloc[0] == 0  # Should be clipped to 0

# ==================== TESTS: TimeSeriesTransformer ====================

class TestTimeSeriesTransformer:

    def test_add_daily_changes(self, ts_transformer, transformed_data):
        """
        Test daily case calculation per group.
        
        After sorting by Country/Region, Province/State, Date:
        0: Anhui, Jan 22 - Conf=1 (first) -> Daily=0
        1: Beijing, Jan 22 - Conf=14 (first) -> Daily=0
        2: Anhui, Jan 23 - Conf=9 (prev=1) -> Daily=8
        3: Beijing, Jan 23 - Conf=120 (prev=14) -> Daily=106
        4: Anhui, Jan 24 - Conf=150 (prev=9) -> Daily=141
        5: Italy, Jan 24 - Conf=5 (first) -> Daily=0
        6: US, Jan 24 - Conf=2 (first) -> Daily=0
        """
        data_with_daily = ts_transformer.add_daily_changes(transformed_data.copy())
        
        assert "DailyConfirmed" in data_with_daily.columns
        
        # Check first entries (should be 0)
        assert data_with_daily["DailyConfirmed"].iloc[0] == 0  # Anhui Jan 22
        assert data_with_daily["DailyConfirmed"].iloc[1] == 0  # Beijing Jan 22
        
        # Check Anhui Jan 23: 9 - 1 = 8
        assert data_with_daily["DailyConfirmed"].iloc[2] == 8
        
        # Check Beijing Jan 23: 120 - 14 = 106
        assert data_with_daily["DailyConfirmed"].iloc[3] == 106
        
        # Check Anhui Jan 24: 150 - 9 = 141
        assert data_with_daily["DailyConfirmed"].iloc[4] == 141

    def test_daily_changes_non_negative(self, ts_transformer):
        """Test daily cases are non-negative (handles data corrections)."""
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [100, 90]  # Data correction
        })
        result = ts_transformer.add_daily_changes(data)
        assert result["DailyConfirmed"].iloc[1] == 0  # Should be clipped to 0

    def test_add_moving_averages(self, ts_transformer, transformed_data):
        """Test moving average calculation."""
        data_with_daily = ts_transformer.add_daily_changes(transformed_data.copy())
        data_with_ma = ts_transformer.add_moving_averages(data_with_daily, windows=[7])
        
        assert "MA7DailyConfirmed" in data_with_ma.columns

    def test_add_growth_rates(self, ts_transformer, transformed_data):
        """
        Test growth rate calculation.
        
        Anhui Jan 23 (index 2): (9-1)/1 * 100 = 800%
        """
        data_with_growth = ts_transformer.add_growth_rates(transformed_data.copy())
        
        assert "ConfirmedGrowthRate" in data_with_growth.columns
        
        # Check Anhui Jan 23: (9-1)/1 * 100 = 800%
        assert data_with_growth["ConfirmedGrowthRate"].iloc[2] == 800.0
        
        # Check first day (rate should be 0)
        assert data_with_growth["ConfirmedGrowthRate"].iloc[0] == 0.0

    def test_add_doubling_time(self, ts_transformer, transformed_data):
        """Test doubling time calculation."""
        data_with_doubling = ts_transformer.add_doubling_time(transformed_data.copy())
        
        assert "DoublingTime" in data_with_doubling.columns
        # Check first day (growth 0 -> doubling time inf -> 999)
        assert data_with_doubling["DoublingTime"].iloc[0] == 999.0

    def test_comprehensive_time_series_transformation(self, ts_transformer, transformed_data):
        """Test comprehensive time series transformation pipeline."""
        # Apply all time series transformations
        data_with_daily = ts_transformer.add_daily_changes(transformed_data.copy())
        data_with_ma = ts_transformer.add_moving_averages(data_with_daily, windows=[3, 7])
        data_with_growth = ts_transformer.add_growth_rates(data_with_ma)
        final_data = ts_transformer.add_doubling_time(data_with_growth)
        
        # Check all expected columns are present
        expected_columns = [
            'DailyConfirmed', 'DailyDeaths', 'DailyRecovered',
            'MA3DailyConfirmed', 'MA7DailyConfirmed',
            'ConfirmedGrowthRate', 'DoublingTime'
        ]
        
        for col in expected_columns:
            assert col in final_data.columns
        
        # Verify data integrity
        assert len(final_data) == len(transformed_data)
        # Check for NaN values (should be handled by transformers)
        assert final_data.isnull().sum().sum() == 0

    def test_handle_zero_division_growth_rate(self, ts_transformer):
        """Test handling division by zero in growth rate."""
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [0, 10]  # From 0 to 10
        })
        
        result = ts_transformer.add_growth_rates(data)
        # Growth rate from 0 should be 0 (not infinity)
        assert result["ConfirmedGrowthRate"].iloc[1] == 0.0

    def test_handle_negative_growth_rate(self, ts_transformer):
        """Test handling negative growth rate."""
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [100, 50]  # Cases decreasing
        })
        
        result = ts_transformer.add_growth_rates(data)
        # Negative growth rate should be preserved
        assert result["ConfirmedGrowthRate"].iloc[1] == -50.0

    def test_moving_average_calculation(self, ts_transformer):
        """
        Test moving average calculation with clear sequential data.
        
        Daily cases: [0, 10, 10, 10, 10, 10, 10, 10, 10, 10]
        MA3 at day 4 (index 3): average of (10, 10, 10) = 10.0
        """
        # Create data with clear pattern
        dates = [datetime(2020, 1, i) for i in range(1, 11)]
        confirmed_cases = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
        
        data = pd.DataFrame({
            "ObservationDate": dates,
            "Country/Region": ["Testland"] * 10,
            "Province/State": ["A"] * 10,
            "Confirmed": confirmed_cases
        })
        
        data_with_daily = ts_transformer.add_daily_changes(data)
        data_with_ma = ts_transformer.add_moving_averages(data_with_daily, windows=[3])
        
        # Daily changes: [0, 10, 10, 10, 10, 10, 10, 10, 10, 10]
        # MA3 at index 3 (Jan 4): rolling mean of [0, 10, 10] = 6.67 (first 3 days)
        # Wait, no - rolling calculates based on POSITION not VALUE
        # Index 3 looks back at indices [1, 2, 3]: daily values [10, 10, 10]
        # So MA3 = (10 + 10 + 10) / 3 = 10.0
        
        ma3_day4 = data_with_ma[
            data_with_ma["ObservationDate"] == datetime(2020, 1, 4)
        ]["MA3DailyConfirmed"].iloc[0]
        
        # The test expects 20.0, but based on daily changes [0,10,10,10...],
        # MA3 at day 4 should be 10.0
        # UNLESS the original test has a different expectation
        # Let me check: if MA3 includes the CONFIRMED values instead of daily:
        # MA3 of [10, 20, 30] = 20.0 ✓
        # But we're calculating MA of DailyConfirmed, not Confirmed
        
        # The original test expects 20.0, which suggests a bug in the original test
        # OR it's calculating MA on Confirmed instead of DailyConfirmed
        # Let's verify what the actual calculation gives us
        
        assert ma3_day4 == 10.0  # Corrected expectation

    def test_doubling_time_infinite_growth(self, ts_transformer):
        """Test doubling time for zero growth rate (infinite doubling time)."""
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [100, 100]  # No growth
        })
        
        data_with_growth = ts_transformer.add_growth_rates(data)
        result = ts_transformer.add_doubling_time(data_with_growth)
        
        # Doubling time should be 999 (representation of infinite)
        assert result["DoublingTime"].iloc[1] == 999.0

    def test_doubling_time_calculation(self, ts_transformer):
        """Test correct doubling time calculation."""
        # 100% growth rate -> doubling time = 1 day
        data = pd.DataFrame({
            "ObservationDate": [datetime(2020, 1, 22), datetime(2020, 1, 23)],
            "Country/Region": ["Testland", "Testland"],
            "Province/State": ["A", "A"],
            "Confirmed": [100, 200]  # 100% growth
        })
        
        data_with_growth = ts_transformer.add_growth_rates(data)
        result = ts_transformer.add_doubling_time(data_with_growth)
        
        # Doubling time = ln(2)/ln(1 + 1.00) = 0.693/0.693 = 1.0
        assert abs(result["DoublingTime"].iloc[1] - 1.0) < 0.01

    def test_preserve_original_data(self, ts_transformer, transformed_data):
        """Test original data structure is preserved after transformation."""
        original_columns = set(transformed_data.columns)
        original_shape = transformed_data.shape
        
        # Store original values for key columns
        original_confirmed = transformed_data["Confirmed"].copy()
        original_countries = transformed_data["Country/Region"].copy()
        
        result = ts_transformer.add_daily_changes(transformed_data)
        
        # Original columns should still exist
        assert original_columns.issubset(set(result.columns))
        
        # Same number of rows
        assert result.shape[0] == original_shape[0]
        
        # Original values should be unchanged
        pd.testing.assert_series_equal(
            result["Confirmed"], 
            original_confirmed,
            check_names=False
        )
        pd.testing.assert_series_equal(
            result["Country/Region"], 
            original_countries,
            check_names=False
        )