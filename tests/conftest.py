# ===================================================================
# File: tests/conftest.py
# (Updated - menambahkan fixtures untuk advanced analytics)
# ===================================================================

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from typing import Generator
import logging
import pandas as pd
import numpy as np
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
    """Configure logging for test session."""
    test_log_dir = project_root / "logs" / "test"
    setup_logging(log_dir=test_log_dir, log_level=logging.DEBUG)
    logger = logging.getLogger(__name__)
    logger.info("Logging configured for test session at DEBUG level.")

# --- API Client Fixtures (Function) ---
@pytest.fixture(scope="function")
def client() -> Generator[TestClient, None, None]:
    """Provide clean TestClient instance for each test."""
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_app():
    """Provide FastAPI app instance for dependency overrides."""
    app.dependency_overrides.clear()
    yield app
    app.dependency_overrides.clear()

# --- Sample Data Fixtures (Module) ---
@pytest.fixture(scope="module")
def sample_processed_data() -> pd.DataFrame:
    """
    Fixture for processed data (used by aggregators, services, report generators).
    
    This represents data after transformation pipeline:
    - 3 countries: China (3 days), US (2 days), Italy (1 day)
    - Includes all derived metrics: Active, CFR, RecoveryRate, Daily metrics
    """
    data = {
        'ObservationDate': [
            datetime(2020, 1, 22), datetime(2020, 1, 23), datetime(2020, 1, 24),  # China
            datetime(2020, 1, 23), datetime(2020, 1, 24),  # US
            datetime(2020, 1, 24)  # Italy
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

# --- Advanced Analytics Fixtures (Module) ---
@pytest.fixture(scope="module")
def sample_advanced_analytics_data() -> pd.DataFrame:
    """
    Fixture for advanced analytics testing.
    
    Extended dataset with more countries and dates for comprehensive testing
    of clustering, anomaly detection, and other advanced features.
    """
    dates = pd.date_range(start='2020-01-01', end='2020-03-31', freq='D')
    countries = ['US', 'China', 'Italy', 'Brazil', 'India', 'Germany', 'France', 'UK', 'Japan', 'South Korea']
    
    # Create more realistic data patterns
    np.random.seed(42)  # For reproducible tests
    
    data = []
    for i, date in enumerate(dates):
        for country in countries:
            # Create some realistic patterns
            base_cases = {
                'US': 1000, 'China': 800, 'Italy': 600, 'Brazil': 400, 
                'India': 300, 'Germany': 200, 'France': 150, 'UK': 120, 
                'Japan': 100, 'South Korea': 80
            }
            
            growth_factor = 1.05 + (i * 0.001)  # Slight growth over time
            confirmed = int(base_cases[country] * growth_factor * (1 + np.random.normal(0, 0.1)))
            deaths = int(confirmed * (0.01 + np.random.normal(0, 0.005)))
            recovered = int(confirmed * (0.6 + np.random.normal(0, 0.1)))
            
            data.append({
                'ObservationDate': date,
                'Country/Region': country,
                'Province/State': 'Unknown',
                'Confirmed': max(confirmed, 0),
                'Deaths': max(deaths, 0),
                'Recovered': max(recovered, 0),
                'Active': max(confirmed - deaths - recovered, 0),
                'CFR': (deaths / confirmed * 100) if confirmed > 0 else 0,
                'RecoveryRate': (recovered / confirmed * 100) if confirmed > 0 else 0,
                'DailyConfirmed': max(int(np.random.normal(50, 20)), 0),
                'DailyDeaths': max(int(np.random.normal(5, 2)), 0),
                'DailyRecovered': max(int(np.random.normal(30, 10)), 0),
                'Year': date.year,
                'Month': date.month,
                'WeekOfYear': date.isocalendar()[1],
                'DayOfWeek': date.weekday()
            })
    
    return pd.DataFrame(data)

@pytest.fixture(scope="module")
def anomaly_test_data() -> pd.DataFrame:
    """
    Fixture specifically for anomaly detection testing.
    
    Includes some obvious outliers for testing anomaly detection algorithms.
    """
    dates = pd.date_range(start='2020-01-01', end='2020-01-31', freq='D')
    countries = ['Normal1', 'Normal2', 'Normal3', 'Outlier1', 'Outlier2']
    
    data = []
    for date in dates:
        for country in countries:
            if 'Outlier' in country:
                # Create outlier patterns
                if country == 'Outlier1':
                    confirmed = np.random.randint(50000, 100000)  # Very high cases
                    deaths = np.random.randint(5000, 10000)       # Very high deaths
                else:
                    confirmed = np.random.randint(10, 50)         # Very low cases
                    deaths = np.random.randint(8, 15)             # Very high death ratio
            else:
                confirmed = np.random.randint(1000, 5000)
                deaths = np.random.randint(10, 100)
            
            recovered = int(confirmed * np.random.uniform(0.3, 0.8))
            
            data.append({
                'ObservationDate': date,
                'Country/Region': country,
                'Confirmed': confirmed,
                'Deaths': deaths,
                'Recovered': recovered,
                'CFR': (deaths / confirmed * 100) if confirmed > 0 else 0,
                'RecoveryRate': (recovered / confirmed * 100) if confirmed > 0 else 0,
            })
    
    return pd.DataFrame(data)

@pytest.fixture(scope="module")
def wave_test_data() -> pd.DataFrame:
    """
    Fixture for epidemic wave detection testing.
    
    Creates synthetic data with clear wave patterns.
    """
    dates = pd.date_range(start='2020-01-01', end='2020-12-31', freq='D')
    
    # Create wave patterns: 3 clear waves
    def create_wave_pattern(dates):
        pattern = []
        for i, date in enumerate(dates):
            # First wave: Jan-Mar
            if i < 90:
                cases = 100 * np.sin(i * 0.07) ** 2 + np.random.normal(0, 10)
            # Second wave: Jun-Aug  
            elif 150 < i < 240:
                cases = 200 * np.sin((i-150) * 0.05) ** 2 + np.random.normal(0, 15)
            # Third wave: Oct-Dec
            elif 270 < i:
                cases = 150 * np.sin((i-270) * 0.06) ** 2 + np.random.normal(0, 12)
            else:
                cases = np.random.normal(20, 5)
            
            pattern.append(max(int(cases), 0))
        return pattern
    
    daily_cases = create_wave_pattern(dates)
    cumulative_cases = np.cumsum(daily_cases)
    
    data = []
    for i, date in enumerate(dates):
        data.append({
            'ObservationDate': date,
            'Country/Region': 'TestCountry',
            'Confirmed': cumulative_cases[i],
            'Deaths': int(cumulative_cases[i] * 0.02),
            'Recovered': int(cumulative_cases[i] * 0.6),
            'DailyConfirmed': daily_cases[i],
            'CFR': 2.0,
            'RecoveryRate': 60.0,
        })
    
    return pd.DataFrame(data)

@pytest.fixture(scope="module")
def clustering_test_data() -> pd.DataFrame:
    """
    Fixture for clustering analysis testing.
    
    Creates distinct clusters of countries with similar characteristics.
    """
    # Define clusters with distinct patterns
    clusters = {
        'cluster_high_cases_high_cfr': [
            {'Country/Region': 'Country_H1', 'Confirmed': 100000, 'Deaths': 5000, 'CFR': 5.0, 'RecoveryRate': 40.0},
            {'Country/Region': 'Country_H2', 'Confirmed': 80000, 'Deaths': 4000, 'CFR': 5.0, 'RecoveryRate': 45.0},
        ],
        'cluster_medium_cases_low_cfr': [
            {'Country/Region': 'Country_M1', 'Confirmed': 30000, 'Deaths': 600, 'CFR': 2.0, 'RecoveryRate': 70.0},
            {'Country/Region': 'Country_M2', 'Confirmed': 25000, 'Deaths': 500, 'CFR': 2.0, 'RecoveryRate': 75.0},
        ],
        'cluster_low_cases_medium_cfr': [
            {'Country/Region': 'Country_L1', 'Confirmed': 5000, 'Deaths': 100, 'CFR': 2.0, 'RecoveryRate': 80.0},
            {'Country/Region': 'Country_L2', 'Confirmed': 3000, 'Deaths': 60, 'CFR': 2.0, 'RecoveryRate': 85.0},
        ]
    }
    
    data = []
    latest_date = datetime(2020, 3, 31)
    
    for cluster_name, countries in clusters.items():
        for country_data in countries:
            data.append({
                'ObservationDate': latest_date,
                'Country/Region': country_data['Country/Region'],
                'Confirmed': country_data['Confirmed'],
                'Deaths': country_data['Deaths'],
                'Recovered': int(country_data['Confirmed'] * country_data['RecoveryRate'] / 100),
                'CFR': country_data['CFR'],
                'RecoveryRate': country_data['RecoveryRate'],
                'Active': country_data['Confirmed'] - country_data['Deaths'] - int(country_data['Confirmed'] * country_data['RecoveryRate'] / 100)
            })
    
    return pd.DataFrame(data)

@pytest.fixture(scope="module")
def correlation_test_data() -> pd.DataFrame:
    """
    Fixture for correlation analysis testing.
    
    Creates data with strong correlations between some countries.
    """
    dates = pd.date_range(start='2020-01-01', end='2020-02-29', freq='D')
    
    # Create correlated time series
    base_trend = np.sin(np.arange(len(dates)) * 0.1) * 1000 + 5000
    
    data = []
    for i, date in enumerate(dates):
        # Highly correlated countries
        data.extend([
            {
                'ObservationDate': date,
                'Country/Region': 'Country_A',
                'Confirmed': int(base_trend[i] + np.random.normal(0, 100)),
            },
            {
                'ObservationDate': date,
                'Country/Region': 'Country_B', 
                'Confirmed': int(base_trend[i] * 0.8 + np.random.normal(0, 100)),
            },
            {
                'ObservationDate': date,
                'Country/Region': 'Country_C',
                'Confirmed': int(base_trend[i] * 1.2 + np.random.normal(0, 100)),
            },
            # Less correlated country
            {
                'ObservationDate': date,
                'Country/Region': 'Country_D',
                'Confirmed': int(np.random.normal(3000, 500)),
            }
        ])
    
    return pd.DataFrame(data)

@pytest.fixture(scope="module")
def resilience_test_data() -> pd.DataFrame:
    """
    Fixture for resilience index testing.
    
    Creates countries with varying resilience characteristics.
    """
    countries = [
        # High resilience: high recovery, low CFR
        {'Country/Region': 'HighResilience1', 'Confirmed': 50000, 'Deaths': 500, 'Recovered': 45000, 'CFR': 1.0, 'RecoveryRate': 90.0},
        {'Country/Region': 'HighResilience2', 'Confirmed': 40000, 'Deaths': 400, 'Recovered': 36000, 'CFR': 1.0, 'RecoveryRate': 90.0},
        # Medium resilience
        {'Country/Region': 'MediumResilience1', 'Confirmed': 60000, 'Deaths': 3000, 'Recovered': 42000, 'CFR': 5.0, 'RecoveryRate': 70.0},
        {'Country/Region': 'MediumResilience2', 'Confirmed': 30000, 'Deaths': 1500, 'Recovered': 21000, 'CFR': 5.0, 'RecoveryRate': 70.0},
        # Low resilience: low recovery, high CFR
        {'Country/Region': 'LowResilience1', 'Confirmed': 70000, 'Deaths': 14000, 'Recovered': 35000, 'CFR': 20.0, 'RecoveryRate': 50.0},
        {'Country/Region': 'LowResilience2', 'Confirmed': 20000, 'Deaths': 4000, 'Recovered': 10000, 'CFR': 20.0, 'RecoveryRate': 50.0},
    ]
    
    data = []
    latest_date = datetime(2020, 3, 31)
    
    for country_data in countries:
        data.append({
            'ObservationDate': latest_date,
            'Country/Region': country_data['Country/Region'],
            'Confirmed': country_data['Confirmed'],
            'Deaths': country_data['Deaths'],
            'Recovered': country_data['Recovered'],
            'CFR': country_data['CFR'],
            'RecoveryRate': country_data['RecoveryRate'],
            'Active': country_data['Confirmed'] - country_data['Deaths'] - country_data['Recovered']
        })
    
    return pd.DataFrame(data)

# --- Mock Fixtures for Advanced Analytics (Function) ---
@pytest.fixture(scope="function")
def mock_advanced_analytics_service(mocker):
    """Mock AdvancedAnalyticsService dengan return values yang sesuai."""
    from src.application.services.advanced_analytics_service import AdvancedAnalyticsService
    
    service = mocker.MagicMock(spec=AdvancedAnalyticsService)
    
    # Mock anomaly detection
    mock_anomaly_data = pd.DataFrame({
        'Country/Region': ['Outlier1', 'Outlier2'],
        'Confirmed': [50000, 100],
        'Deaths': [5000, 50],
        'IsAnomaly': [True, True],
        'AnomalyScore': [-1.8, -1.5]
    })
    service.detect_anomalies.return_value = mock_anomaly_data
    
    # Mock epidemic waves
    mock_wave_data = pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=30, freq='D'),
        'DailyCases': np.random.randint(0, 1000, 30),
        'MovingAverage': np.random.randint(0, 800, 30),
        'IsPeak': [False] * 25 + [True] * 5,
        'IsTrough': [True] * 5 + [False] * 25
    })
    service.analyze_epidemic_waves.return_value = mock_wave_data
    
    # Mock reproduction number
    mock_rt_data = pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=30, freq='D'),
        'R_t_Smoothed': np.random.uniform(0.5, 3.0, 30),
        'Confirmed': np.cumsum(np.random.randint(0, 1000, 30))
    })
    service.calculate_reproduction_number.return_value = mock_rt_data
    
    # Mock clustering
    mock_cluster_data = {
        'clusters': [
            {'cluster_id': 0, 'num_countries': 3, 'avg_confirmed': 75000.0},
            {'cluster_id': 1, 'num_countries': 2, 'avg_confirmed': 25000.0}
        ],
        'inertia': 123.45
    }
    service.perform_clustering.return_value = mock_cluster_data
    
    # Mock correlation network
    mock_network = {
        'nodes': [
            {'id': 'US', 'cases': 100000, 'degree': 3},
            {'id': 'China', 'cases': 80000, 'degree': 2}
        ],
        'edges': [
            {'source': 'US', 'target': 'China', 'weight': 0.85}
        ]
    }
    service.build_correlation_network.return_value = mock_network
    
    # Mock lag correlation
    mock_lag_data = pd.DataFrame({
        'Lag': range(-10, 11),
        'Correlation': np.sin(np.arange(-10, 11) * 0.3) * 0.8
    })
    service.calculate_lag_correlation.return_value = mock_lag_data
    
    # Mock resilience
    mock_resilience_data = pd.DataFrame({
        'Country/Region': ['NZ', 'AU', 'TW', 'SG', 'KR'],
        'ResilienceIndex': [95.0, 92.5, 90.0, 88.5, 87.0]
    })
    service.calculate_resilience.return_value = mock_resilience_data
    
    return service

@pytest.fixture(scope="function")
def mock_advanced_visualization_generator(mocker):
    """Mock AdvancedVisualizationGenerator."""
    from src.application.reports.advanced_visualization_generator import AdvancedVisualizationGenerator
    
    generator = mocker.MagicMock(spec=AdvancedVisualizationGenerator)
    
    # Mock semua method generate untuk return MagicMock Figure
    mock_figure = mocker.MagicMock()
    generator.generate_anomaly_detection_plot.return_value = mock_figure
    generator.generate_epidemic_waves_plot.return_value = mock_figure
    generator.generate_rt_plot.return_value = mock_figure
    generator.generate_cluster_plot.return_value = mock_figure
    generator.generate_correlation_heatmap_advanced.return_value = mock_figure
    generator.generate_lag_correlation_plot.return_value = mock_figure
    generator.generate_resilience_ranking_plot.return_value = mock_figure
    
    return generator

@pytest.fixture(scope="function")
def mock_advanced_analytics_aggregator(mocker):
    """Mock AdvancedAnalyticsAggregator."""
    from src.application.aggregators.advanced_analytics_aggregator import AdvancedAnalyticsAggregator
    
    aggregator = mocker.MagicMock(spec=AdvancedAnalyticsAggregator)
    
    # Mock methods dengan return values yang sesuai
    mock_anomaly_result = pd.DataFrame({
        'Country/Region': ['Test1', 'Test2'],
        'IsAnomaly': [False, True],
        'AnomalyScore': [-0.5, -1.8]
    })
    aggregator.detect_anomalies_isolation_forest.return_value = mock_anomaly_result
    
    mock_wave_result = pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=10, freq='D'),
        'IsPeak': [False] * 8 + [True] * 2
    })
    aggregator.calculate_epidemic_waves.return_value = mock_wave_result
    
    mock_rt_result = pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=10, freq='D'),
        'R_t_Smoothed': np.random.uniform(0.5, 2.5, 10)
    })
    aggregator.calculate_reproduction_number.return_value = mock_rt_result
    
    mock_cluster_result = {
        'clusters': [{'cluster_id': 0, 'num_countries': 2}],
        'inertia': 100.0
    }
    aggregator.perform_clustering_analysis.return_value = mock_cluster_result
    
    mock_network_result = {
        'nodes': [{'id': 'Test'}],
        'edges': []
    }
    aggregator.calculate_correlation_network.return_value = mock_network_result
    
    mock_lag_result = pd.DataFrame({
        'Lag': [-1, 0, 1],
        'Correlation': [0.5, 0.8, 0.3]
    })
    aggregator.calculate_lag_correlation.return_value = mock_lag_result
    
    mock_resilience_result = pd.DataFrame({
        'Country/Region': ['Test'],
        'ResilienceIndex': [85.0]
    })
    aggregator.calculate_resilience_index.return_value = mock_resilience_result
    
    return aggregator