# File: src/application/aggregators/global_aggregator.py

import logging
import pandas as pd
from src.domain.services import DataAggregator
from src.domain.models import GlobalSummary


class GlobalCovidAggregator(DataAggregator):
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def aggregate_global(self, data: pd.DataFrame) -> GlobalSummary:
        self._logger.info("Aggregating global statistics")
        
        # Get latest data per country
        latest_data = self._get_latest_per_country(data)
        
        # Sum across all countries
        total_confirmed = int(latest_data["Confirmed"].sum())
        total_deaths = int(latest_data["Deaths"].sum())
        total_recovered = int(latest_data["Recovered"].sum())
        
        # Use the most recent observation date
        as_of_date = latest_data["ObservationDate"].max()
        
        summary = GlobalSummary(
            total_confirmed=total_confirmed,
            total_deaths=total_deaths,
            total_recovered=total_recovered,
            as_of_date=as_of_date
        )
        
        self._logger.info(
            f"Global summary: {summary.total_confirmed} confirmed, "
            f"{summary.total_deaths} deaths, {summary.total_recovered} recovered"
        )
        
        return summary
    
    def _get_latest_per_country(self, data: pd.DataFrame) -> pd.DataFrame:
        if "Country/Region" not in data.columns:
            raise ValueError("Data must contain 'Country/Region' column")
        
        if "ObservationDate" not in data.columns:
            raise ValueError("Data must contain 'ObservationDate' column")
        
        # Get index of max date per country
        idx = data.groupby("Country/Region")["ObservationDate"].idxmax()
        
        # Return those records
        return data.loc[idx]