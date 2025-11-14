# ===================================================================
# File: tests/test_report_generators.py
# (File tes baru untuk generator laporan)
# ===================================================================

import pytest
import pandas as pd
from matplotlib.figure import Figure
from src.application.reports.time_series_report_generator import TimeSeriesReportGenerator
from src.application.reports.geographical_report_generator import GeographicalReportGenerator
from src.application.reports.statistical_report_generator import StatisticalReportGenerator
from src.application.reports.comparative_report_generator import ComparativeReportGenerator
from src.application.reports.dashboard_report_generator import DashboardReportGenerator
from src.application.reports.advanced_analytics_generator import AdvancedAnalyticsGenerator
from src.domain.models import PredictionResult
from datetime import datetime

# sample_processed_data fixture diambil dari conftest.py

# Data dummy untuk tes generator
@pytest.fixture(scope="module")
def daily_global_data(sample_processed_data):
    agg = TemporalAggregator()
    return agg.aggregate_daily_global(sample_processed_data)

@pytest.fixture(scope="module")
def country_summary_data(sample_processed_data):
    agg = GeographicalAggregator()
    return agg.aggregate_by_country(sample_processed_data)

@pytest.fixture(scope="module")
def global_metrics_data(sample_processed_data):
    agg = StatisticalAggregator()
    return agg.calculate_global_metrics(sample_processed_data)
    
@pytest.fixture(scope="module")
def correlation_data(sample_processed_data):
    agg = StatisticalAggregator()
    return agg.calculate_correlation_matrix(sample_processed_data)

@pytest.fixture(scope="module")
def prediction_data():
    return PredictionResult(
        country="US",
        historical_data=pd.Series([1, 2], index=[datetime(2020, 1, 23), datetime(2020, 1, 24)]),
        predicted_data=pd.Series([3, 4], index=[datetime(2020, 1, 25), datetime(2020, 1, 26)]),
        days_predicted=2
    )

# --- Import Aggregators (dibutuhkan oleh fixtures di atas) ---
from src.application.aggregators.temporal_aggregator import TemporalAggregator
from src.application.aggregators.geographical_aggregator import GeographicalAggregator
from src.application.aggregators.statistical_aggregator import StatisticalAggregator


# --- Tests ---

def test_time_series_report(daily_global_data):
    """Tes generator laporan time series."""
    gen = TimeSeriesReportGenerator()
    fig = gen.generate_global_timeline(daily_global_data)
    assert isinstance(fig, Figure)
    
    fig_daily = gen.generate_daily_new_cases(daily_global_data)
    assert isinstance(fig_daily, Figure)

def test_geographical_report(country_summary_data):
    """Tes generator laporan geografis."""
    gen = GeographicalReportGenerator()
    fig = gen.generate_top_countries_chart(country_summary_data, n=3)
    assert isinstance(fig, Figure)

def test_statistical_report(correlation_data):
    """Tes generator laporan statistik."""
    gen = StatisticalReportGenerator()
    fig = gen.generate_correlation_heatmap(correlation_data)
    assert isinstance(fig, Figure)

def test_comparative_report(sample_processed_data, country_summary_data):
    """Tes generator laporan komparatif."""
    gen = ComparativeReportGenerator()
    fig_timeline = gen.generate_country_comparison_chart(sample_processed_data, ["China", "US"])
    assert isinstance(fig_timeline, Figure)
    
    fig_metric = gen.generate_metric_comparison_chart(country_summary_data, n=3)
    assert isinstance(fig_metric, Figure)

def test_dashboard_report(daily_global_data, country_summary_data, global_metrics_data):
    """Tes generator laporan dashboard."""
    gen = DashboardReportGenerator()
    fig = gen.generate_comprehensive_dashboard(
        daily_global_data, country_summary_data, global_metrics_data
    )
    assert isinstance(fig, Figure)

def test_advanced_analytics_report(prediction_data):
    """Tes generator laporan analitik lanjutan."""
    gen = AdvancedAnalyticsGenerator()
    fig = gen.generate_prediction_timeline_chart(
        prediction_data.historical_data,
        prediction_data.predicted_data,
        "US"
    )
    assert isinstance(fig, Figure)