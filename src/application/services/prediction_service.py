# File: src/application/services/prediction_service.py

import logging
import pandas as pd
import numpy as np
from typing import Dict
from src.domain.repositories import DataSourceRepository
from src.domain.models import PredictionResult
from datetime import timedelta


class PredictionService:
    """
    Service responsible for generating predictive models and forecasts.
    
    Single Responsibility: Handles all prediction-related business logic,
    delegating data retrieval to repository and aggregation to dedicated
    aggregators. Maintains model cache for performance optimization.
    """
    
    def __init__(self, source_repository: DataSourceRepository):
        """
        Initialize prediction service with repository dependency.
        
        Args:
            source_repository: Repository for data access
        """
        self._source_repo = source_repository
        self._logger = logging.getLogger(self.__class__.__name__)
        self._models: Dict[str, object] = {}

    def get_prediction(
        self, 
        data_id: str, 
        country: str, 
        days_to_predict: int = 7
    ) -> PredictionResult:
        """
        Generate future predictions for a specific country.
        
        Args:
            data_id: Identifier for the dataset
            country: Country name for prediction
            days_to_predict: Number of days to forecast
            
        Returns:
            PredictionResult containing historical and predicted data
            
        Raises:
            ValueError: If no historical data exists for the country
            Exception: If prediction computation fails
        """
        self._logger.info(f"Generating prediction for {country} for {days_to_predict} days")
        
        try:
            # Retrieve historical data
            data = self._source_repo.load_processed_data(data_id)
            
            # Get country timeline using aggregator
            country_timeline = self._extract_country_timeline(data, country)
            
            # Train or retrieve cached model
            model = self._get_or_train_model(country, country_timeline)
            
            # Generate predictions
            last_date = self._ensure_datetime(country_timeline.index.max())
            predicted_series = self._generate_forecast(
                country_timeline, 
                last_date, 
                days_to_predict
            )
            
            return PredictionResult(
                country=country,
                historical_data=country_timeline,
                predicted_data=predicted_series,
                days_predicted=days_to_predict
            )
            
        except Exception as e:
            self._logger.error(f"Prediction failed for {country}: {e}", exc_info=True)
            raise

    def _extract_country_timeline(
        self, 
        data: pd.DataFrame, 
        country: str
    ) -> pd.Series:
        """
        Extract confirmed cases timeline for a specific country.
        
        Delegates aggregation logic to GeographicalAggregator,
        maintaining separation of concerns.
        """
        from src.application.aggregators.geographical_aggregator import GeographicalAggregator
        
        geo_agg = GeographicalAggregator()
        country_data = geo_agg.get_country_timeline(data, country)
        
        if country_data.empty:
            raise ValueError(f"No historical data for {country}")
        
        return country_data.set_index("ObservationDate")["Confirmed"]

    def _generate_forecast(
        self,
        historical_data: pd.Series,
        last_date: pd.Timestamp,
        days: int
    ) -> pd.Series:
        """
        Generate forecast using simple linear extrapolation.
        
        Production implementation would use ARIMA, Prophet, or ML models.
        This placeholder uses recent average daily increase.
        """
        # Calculate average daily increase from last 7 days
        avg_daily_increase = historical_data.diff().tail(7).mean()
        avg_daily_increase = max(0, avg_daily_increase)  # Non-negative
        
        # Generate future dates
        future_dates = pd.date_range(
            start=last_date + timedelta(days=1), 
            periods=days
        )
        
        # Calculate predictions
        predicted_values = []
        current_value = float(historical_data.iloc[-1])  # Convert to float
        
        for _ in range(days):
            current_value += avg_daily_increase
            predicted_values.append(current_value)
        
        # FIX: Convert to int64 (NumPy integer) to avoid float coercion error
        predicted_values_int = np.array(predicted_values, dtype=np.int64)
        
        return pd.Series(predicted_values_int, index=future_dates)

    def _get_or_train_model(self, country: str, data: pd.Series) -> object:
        """
        Retrieve cached model or train new one.
        
        Implements simple caching strategy. Production version would
        include model versioning and retraining logic.
        """
        if country in self._models:
            self._logger.debug(f"Using cached model for {country}")
            return self._models[country]
        
        self._logger.info(f"Training placeholder model for {country}...")
        
        # Train model (placeholder)
        last_date = self._ensure_datetime(data.index.max())
        model_placeholder = {
            "last_value": float(data.iloc[-1]),
            "last_date": last_date
        }
        
        self._models[country] = model_placeholder
        return model_placeholder

    @staticmethod
    def _ensure_datetime(date_value) -> pd.Timestamp:
        """
        Ensure date value is a pandas Timestamp.
        
        Handles conversion from various date formats to ensure
        consistent datetime arithmetic operations.
        """
        if isinstance(date_value, str):
            return pd.to_datetime(date_value)
        return pd.Timestamp(date_value)