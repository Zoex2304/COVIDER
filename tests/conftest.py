# ===================================================================
# File: tests/conftest.py
# (Diperbarui untuk menambahkan fixture data yang diproses)
# ===================================================================

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from typing import Generator
import logging
import pandas as pd
from datetime import datetime

# --- Setup Path ---
project_root = Path(__file__).resolve().parent.parent
src_dir = project_root / "src"

if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

try:
    from api.main import app
    from utils.logger import setup_logging
except ImportError as e:
    print(f"Error: Could not import 'app' or 'setup_logging' in conftest.py.")
    print(f"Details: {e}")
    sys.exit(1)

# --- Logging Fixture (Session) ---
@pytest.fixture(scope="session", autouse=True)
def setup_test_logging():
    """Mengatur logging untuk sesi tes."""
    test_log_dir = project_root / "logs" / "test"
    setup_logging(log_dir=test_log_dir, log_level=logging.DEBUG)
    logger = logging.getLogger(__name__)
    logger.info("Logging dikonfigurasi untuk sesi tes pada level DEBUG.")

# --- API Client Fixture (Function) ---
@pytest.fixture(scope="function")
def client() -> Generator[TestClient, None, None]:
    """Menyediakan instance TestClient FastAPI yang bersih untuk setiap tes."""
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_app():
    """Menyediakan instance app FastAPI untuk dependency override."""
    app.dependency_overrides.clear()
    yield app
    app.dependency_overrides.clear()

# --- Fixture Data (Module) ---
@pytest.fixture(scope="module")
def sample_raw_data() -> pd.DataFrame:
    """Fixture data mentah (sebelum transformasi)."""
    return pd.DataFrame(
        {
            "SNo": [1, 2, 3, 4, 5],
            "ObservationDate": ["01/22/2020", "01/22/2020", "01/23/2020", "01/23/2020", "01/24/2020"],
            "Province/State": ["Anhui", "Beijing", "Anhui", "Beijing", "Anhui"],
            "Country/Region": ["Mainland China", "Mainland China", "Mainland China", "Mainland China", "Mainland China"],
            "Last Update": ["1/22/2020 17:00", "1/22/2020 17:00", "1/23/2020 17:00", "1/23/2020 17:00", "1/24/2020 17:00"],
            "Confirmed": [1.0, 14.0, 9.0, 22.0, 15.0],
            "Deaths": [0.0, 0.0, 0.0, 0.0, 0.0],
            "Recovered": [0.0, 0.0, 0.0, 0.0, 2.0],
        }
    )

@pytest.fixture(scope="module")
def sample_processed_data() -> pd.DataFrame:
    """
    Fixture data yang sudah diproses (output dari transformer 260 baris).
    Ini digunakan untuk menguji aggregator, service, dan generator laporan.
    """
    data = {
        'ObservationDate': [
            datetime(2020, 1, 22), datetime(2020, 1, 23), datetime(2020, 1, 24), # China
            datetime(2020, 1, 23), datetime(2020, 1, 24), # US
            datetime(2020, 1, 24) # Italy
        ],
        'Country/Region': ['China', 'China', 'China', 'US', 'US', 'Italy'],
        'Province/State': ['Unknown', 'Unknown', 'Unknown', 'Washington', 'Washington', 'Unknown'],
        'Confirmed': [100, 120, 150, 1, 2, 5],
        'Deaths': [2, 3, 5, 0, 0, 1],
        'Recovered': [10, 15, 20, 0, 1, 0],
        'Active': [88, 102, 125, 1, 1, 4],
        'CFR': [2.0, 2.5, 3.33, 0.0, 0.0, 20.0],
        'RecoveryRate': [10.0, 12.5, 13.33, 0.0, 50.0, 0.0],
        'DailyConfirmed': [0, 20, 30, 0, 1, 0],
        'DailyDeaths': [0, 1, 2, 0, 0, 0],
        'DailyRecovered': [0, 5, 5, 0, 1, 0],
        'Year': [2020, 2020, 2020, 2020, 2020, 2020],
        'Month': [1, 1, 1, 1, 1, 1],
        'WeekOfYear': [4, 4, 4, 4, 4, 4],
        'DayOfWeek': [2, 3, 4, 3, 4, 4]
    }
    return pd.DataFrame(data)