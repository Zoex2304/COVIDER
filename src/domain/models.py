# File: src/domain/models.py

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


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