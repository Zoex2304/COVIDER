# ===================================================================
# File: src/domain/models.py
# (File dimodifikasi untuk menambah model baru)
# ===================================================================

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Tuple
import pandas as pd


@dataclass(frozen=True)
class CovidRecord:
    observation_date: datetime
    country: str
    confirmed: int
    deaths: int
    recovered: int
    province: Optional[str] = None
    last_update: Optional[datetime] = None
    
    def __post_init__(self):
        if self.confirmed < 0:
            raise ValueError("Confirmed cases cannot be negative")
        if self.deaths < 0:
            raise ValueError("Deaths cannot be negative")
        if self.recovered < 0:
            raise ValueError("Recovered cases cannot be negative")
        if self.deaths > self.confirmed:
            raise ValueError("Deaths cannot exceed confirmed cases")


@dataclass(frozen=True)
class GlobalSummary:
    total_confirmed: int
    total_deaths: int
    total_recovered: int
    as_of_date: datetime
    
    @property
    def active_cases(self) -> int:
        return self.total_confirmed - self.total_deaths - self.total_recovered
    
    @property
    def mortality_rate(self) -> float:
        if self.total_confirmed == 0:
            return 0.0
        return (self.total_deaths / self.total_confirmed) * 100
    
    @property
    def recovery_rate(self) -> float:
        if self.total_confirmed == 0:
            return 0.0
        return (self.total_recovered / self.total_confirmed) * 100

# ===================================================================
# Model Baru Ditambahkan Di Sini
# ===================================================================

@dataclass(frozen=True)
class TimeSeriesData:
    """
    Represents aggregated time series data.
    """
    dates: List[datetime]
    confirmed: List[int]
    deaths: List[int]
    recovered: List[int]
    active: List[int]
    daily_confirmed: List[int]

@dataclass(frozen=True)
class CountrySummary:
    """
    Represents a snapshot summary for a single country.
    """
    country: str
    confirmed: int
    deaths: int
    recovered: int
    active: int
    cfr: float
    recovery_rate: float
    last_updated: datetime

@dataclass(frozen=True)
class StatisticalMetrics:
    """
    Represents key statistical metrics for a dataset.
    """
    metric: str
    mean: float
    median: float
    std_dev: float
    min_val: float
    max_val: float
    q1: float  # 25th percentile
    q3: float  # 75th percentile
    correlation_matrix: Optional[Dict[str, Dict[str, float]]] = None

@dataclass(frozen=True)
class DashboardKPI:
    """
    Represents a single Key Performance Indicator for the dashboard.
    """
    label: str
    value: float | int | str
    format: str  # e.g., "number", "percentage", "string"
    color_hint: Optional[str] = None
    trend: Optional[float] = None # e.g., 7-day change

@dataclass(frozen=True)
class PredictionResult:
    """
    Holds the results of a prediction model.
    """
    country: str
    historical_data: pd.Series
    predicted_data: pd.Series
    days_predicted: int
    model_name: str = "SimpleForecast"
    confidence_interval: Optional[Tuple[pd.Series, pd.Series]] = None