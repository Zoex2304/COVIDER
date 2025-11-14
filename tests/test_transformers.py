# File: tests/test_transformers.py

import pytest
import pandas as pd
import numpy as np
from src.application.transformers.covid_data_transformer import CovidDataTransformer


@pytest.fixture
def transformer():
    """Fixture providing transformer instance."""
    return CovidDataTransformer()


@pytest.fixture
def sample_raw_data():
    """Fixture providing sample raw data."""
    return pd.DataFrame(
        {
            "SNo": [1, 2, 3, 4],
            "ObservationDate": ["01/22/2020", "01/23/2020", "01/24/2020", "01/25/2020"],
            "Province/State": ["Anhui", "Beijing", np.nan, "Shanghai"],
            "Country/Region": ["Mainland China", "China", "US", "Japan"],
            "Last Update": [
                "1/22/2020 17:00",
                "1/23/2020 17:00",
                "1/24/2020 17:00",
                "1/25/2020 17:00",
            ],
            "Confirmed": [1.0, 14.0, 6.0, np.nan],
            "Deaths": [0.0, 0.0, 0.0, 1.0],
            "Recovered": [0.0, 0.0, 0.0, 0.0],
        }
    )


class TestCovidDataTransformer:
    """Test suite for COVID data transformer."""

    def test_removes_sno_column(self, transformer, sample_raw_data):
        """Test that SNo column is removed."""
        result = transformer.transform(sample_raw_data)
        assert "SNo" not in result.columns
        assert "Confirmed" in result.columns

    def test_converts_dates(self, transformer, sample_raw_data):
        """Test that date columns are converted to datetime."""
        result = transformer.transform(sample_raw_data)
        assert pd.api.types.is_datetime64_any_dtype(result["ObservationDate"])
        assert pd.api.types.is_datetime64_any_dtype(result["Last Update"])

    def test_fills_missing_province(self, transformer, sample_raw_data):
        """Test that missing provinces are filled with 'Unknown'."""
        result = transformer.transform(sample_raw_data)
        assert result.loc[2, "Province/State"] == "Unknown"
        assert "Anhui" in result["Province/State"].values

    def test_renames_mainland_china(self, transformer, sample_raw_data):
        """Test that 'Mainland China' is renamed to 'China'."""
        result = transformer.transform(sample_raw_data)
        assert result.loc[0, "Country/Region"] == "China"
        assert result.loc[1, "Country/Region"] == "China"
        assert "US" in result["Country/Region"].values

    def test_fills_numeric_nans(self, transformer, sample_raw_data):
        """Test that NaN numeric values are filled with 0."""
        result = transformer.transform(sample_raw_data)
        assert result.loc[3, "Confirmed"] == 0

    def test_converts_numeric_to_int(self, transformer, sample_raw_data):
        """Test that numeric columns are converted to integers."""
        result = transformer.transform(sample_raw_data)
        assert pd.api.types.is_integer_dtype(result["Confirmed"])
        assert pd.api.types.is_integer_dtype(result["Deaths"])
        assert pd.api.types.is_integer_dtype(result["Recovered"])

    def test_removes_invalid_dates(self, transformer):
        """Test that records with invalid dates are removed."""
        data = pd.DataFrame(
            {
                "ObservationDate": ["01/22/2020", np.nan, "01/24/2020"],
                "Confirmed": [1, 2, 3],
                "Deaths": [0, 0, 0],
                "Recovered": [0, 0, 0],
            }
        )

        result = transformer.transform(data)
        assert len(result) == 2

    def test_preserves_valid_data(self, transformer, sample_raw_data):
        """Test that valid data is preserved through transformation."""
        result = transformer.transform(sample_raw_data)
        assert len(result) > 0
        assert result["Confirmed"].sum() == 21  # 1+14+6+0
