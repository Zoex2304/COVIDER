# File: src/api/routes/time_series.py

import logging
import pandas as pd
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional
from src.application.services.time_series_service import TimeSeriesService
from src.infrastructure.di.container import get_container

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/time-series",
    tags=["Time Series"]
)


def get_service() -> TimeSeriesService:
    container = get_container()
    return container.get_time_series_service()


@router.get("/global")
async def get_global_timeline(
    service: TimeSeriesService = Depends(get_service)
):
    """Get global COVID-19 timeline data"""
    log.info("GET /time-series/global called")
    
    try:
        timeline = service.get_global_timeline("covid_19_processed.csv")
        
        # Convert to JSON-serializable format
        result = timeline.to_dict(orient="records")
        
        # FIX: Handle both datetime objects and strings
        for record in result:
            if "ObservationDate" in record:
                date_value = record["ObservationDate"]
                # Check if it's already a string
                if isinstance(date_value, str):
                    record["ObservationDate"] = date_value
                # If it's a datetime/Timestamp, convert it
                elif hasattr(date_value, 'strftime'):
                    record["ObservationDate"] = date_value.strftime("%Y-%m-%d")
                # If it's a pandas Timestamp (which might be converted to int), handle it
                elif isinstance(date_value, (int, float)):
                    record["ObservationDate"] = pd.Timestamp(date_value).strftime("%Y-%m-%d")
        
        return {
            "status": "success",
            "data": result,
            "total_records": len(result)
        }
    
    except FileNotFoundError as e:
        log.error(f"Data not found: {e}")
        raise HTTPException(status_code=404, detail="Processed data not found")
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/country/{country_name}")
async def get_country_timeline(
    country_name: str,
    service: TimeSeriesService = Depends(get_service)
):
    """Get timeline for specific country"""
    log.info(f"GET /time-series/country/{country_name} called")
    
    try:
        timeline = service.get_country_timeline("covid_19_processed.csv", country_name)
        
        result = timeline.to_dict(orient="records")
        
        # FIX: Handle both datetime objects and strings
        for record in result:
            if "ObservationDate" in record:
                date_value = record["ObservationDate"]
                if isinstance(date_value, str):
                    record["ObservationDate"] = date_value
                elif hasattr(date_value, 'strftime'):
                    record["ObservationDate"] = date_value.strftime("%Y-%m-%d")
                elif isinstance(date_value, (int, float)):
                    record["ObservationDate"] = pd.Timestamp(date_value).strftime("%Y-%m-%d")
        
        return {
            "status": "success",
            "country": country_name,
            "data": result,
            "total_records": len(result)
        }
    
    except ValueError as e:
        log.error(f"Invalid country: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/daily-statistics")
async def get_daily_statistics(
    service: TimeSeriesService = Depends(get_service)
):
    """Get daily global statistics"""
    log.info("GET /time-series/daily-statistics called")
    
    try:
        stats = service.get_daily_statistics("covid_19_processed.csv")
        
        result = stats.to_dict(orient="records")
        
        # FIX: Handle both datetime objects and strings
        for record in result:
            if "ObservationDate" in record:
                date_value = record["ObservationDate"]
                if isinstance(date_value, str):
                    record["ObservationDate"] = date_value
                elif hasattr(date_value, 'strftime'):
                    record["ObservationDate"] = date_value.strftime("%Y-%m-%d")
                elif isinstance(date_value, (int, float)):
                    record["ObservationDate"] = pd.Timestamp(date_value).strftime("%Y-%m-%d")
        
        return {
            "status": "success",
            "data": result,
            "total_records": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/date-range")
async def get_date_range(
    service: TimeSeriesService = Depends(get_service)
):
    """Get date range of available data"""
    log.info("GET /time-series/date-range called")
    
    try:
        date_range = service.get_time_range("covid_19_processed.csv")
        
        # FIX: Handle both datetime objects and strings
        start_date = date_range["start_date"]
        end_date = date_range["end_date"]
        
        if isinstance(start_date, str):
            start_date_str = start_date
        elif hasattr(start_date, 'strftime'):
            start_date_str = start_date.strftime("%Y-%m-%d")
        else:
            start_date_str = str(start_date)
            
        if isinstance(end_date, str):
            end_date_str = end_date
        elif hasattr(end_date, 'strftime'):
            end_date_str = end_date.strftime("%Y-%m-%d")
        else:
            end_date_str = str(end_date)
        
        return {
            "status": "success",
            "start_date": start_date_str,
            "end_date": end_date_str,
            "total_days": date_range["total_days"]
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")