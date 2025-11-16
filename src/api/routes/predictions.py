# ===================================================================
# File: src/api/routes/predictions.py
# (Refactored for proper dependency injection testability)
# ===================================================================

import logging
import pandas as pd
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from src.application.services.prediction_service import PredictionService
from src.application.reports.advanced_analytics_generator import AdvancedAnalyticsGenerator
from src.infrastructure.di.container import get_container
from typing import Optional

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"]
)


class PredictionServiceDependency:
    """Dependency provider for PredictionService that can be overridden in tests."""
    
    def __call__(self) -> PredictionService:
        container = get_container()
        return container.get_prediction_service()


# Create singleton instance that can be replaced in tests
_service_dependency = PredictionServiceDependency()


def get_prediction_service() -> PredictionService:
    """Wrapper that delegates to the dependency instance."""
    return _service_dependency()


@router.get("/country/{country_name}")
async def get_country_prediction(
    country_name: str,
    days: int = Query(7, ge=1, le=30, description="Number of days to predict"),
    format: Optional[str] = Query("json", description="Format: json or chart"),
    service: PredictionService = Depends(get_prediction_service)
):
    """
    Get future case predictions for a specific country.
    
    Args:
        country_name: Name of the country
        days: Number of days to predict (1-30)
        format: Output format ('json' or 'chart')
        service: Injected PredictionService instance
        
    Returns:
        JSON response with predictions or PNG chart
    """
    log.info(f"GET /predictions/country/{country_name}?days={days}&format={format}")
    
    try:
        prediction_result = service.get_prediction(
            "covid_19_processed.csv", 
            country_name, 
            days
        )
        
        if format == "chart":
            log.debug("Generating prediction chart")
            generator = AdvancedAnalyticsGenerator()
            figure = generator.generate_prediction_timeline_chart(
                prediction_result.historical_data,
                prediction_result.predicted_data,
                country_name
            )
            
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"prediction_{country_name}_{days}d.png"
            )
            
            return FileResponse(
                report_path,
                media_type="image/png",
                filename=f"prediction_{country_name}.png"
            )

        # Default to JSON
        # FIX: Ensure date is converted to string properly
        last_date = prediction_result.historical_data.index.max()
        
        # Handle different date types
        if isinstance(last_date, str):
            last_date_str = last_date
        elif isinstance(last_date, pd.Timestamp):
            last_date_str = last_date.strftime("%Y-%m-%d")
        elif hasattr(last_date, 'strftime'):
            last_date_str = last_date.strftime("%Y-%m-%d")
        else:
            # Fallback: convert to pandas Timestamp first
            last_date_str = pd.Timestamp(last_date).strftime("%Y-%m-%d")
        
        # ✅ NEW: Convert historical data to dict with proper date formatting
        historical_dict = {}
        for date, value in prediction_result.historical_data.items():
            if isinstance(date, pd.Timestamp):
                date_str = date.strftime("%Y-%m-%d")
            else:
                date_str = str(date)
            historical_dict[date_str] = int(value)
        
        return {
            "status": "success",
            "country": country_name,
            "days_predicted": days,
            "historical_data": historical_dict,  # ✅ ADD THIS
            "predictions": prediction_result.predicted_data.to_dict(),
            "last_actual_date": last_date_str,
            "last_actual_value": int(prediction_result.historical_data.iloc[-1])
        }

    except ValueError as e:
        log.error(f"Prediction error: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        log.error(f"Internal server error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")