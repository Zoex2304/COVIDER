# File: src/api/routes/time_series.py
# (Diperbarui untuk menggunakan container)

import logging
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
    # PERBAIKAN: Ambil service dari container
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
        
        # Convert dates to strings
        for record in result:
            if "ObservationDate" in record:
                record["ObservationDate"] = record["ObservationDate"].strftime("%Y-%m-%d")
        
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
        
        for record in result:
            if "ObservationDate" in record:
                record["ObservationDate"] = record["ObservationDate"].strftime("%Y-%m-%d")
        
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
        
        for record in result:
            if "ObservationDate" in record:
                record["ObservationDate"] = record["ObservationDate"].strftime("%Y-%m-%d")
        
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
        
        return {
            "status": "success",
            "start_date": date_range["start_date"].strftime("%Y-%m-%d"),
            "end_date": date_range["end_date"].strftime("%Y-%m-%d"),
            "total_days": date_range["total_days"]
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")