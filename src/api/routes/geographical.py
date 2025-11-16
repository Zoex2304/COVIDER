# File: src/api/routes/geographical.py
# (Enhanced with summary statistics)

import logging
import pandas as pd
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from src.application.services.geographical_service import GeographicalService
from src.infrastructure.di.container import get_container

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/geographical",
    tags=["Geographical"]
)


class GeographicalServiceDependency:
    """Dependency provider for GeographicalService that can be overridden in tests."""
    
    def __call__(self) -> GeographicalService:
        container = get_container()
        return container.get_geographical_service()


# Create singleton instance that can be replaced in tests
_service_dependency = GeographicalServiceDependency()


def get_service() -> GeographicalService:
    """Wrapper that delegates to the dependency instance."""
    return _service_dependency()


@router.get("/top-countries")
async def get_top_countries(
    metric: str = Query("Confirmed", description="Metric to sort by"),
    limit: int = Query(20, ge=1, le=100, description="Number of countries"),
    service: GeographicalService = Depends(get_service)
):
    """Get top N countries by specified metric with summary statistics"""
    log.info(f"GET /geographical/top-countries?metric={metric}&limit={limit}")
    
    try:
        top_countries = service.get_top_countries(
            "covid_19_processed.csv", 
            metric=metric, 
            n=limit
        )
        
        result = top_countries.to_dict(orient="records")
        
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
        
        # ✅ ADDED: Calculate summary statistics
        summary_stats = {
            "total_countries": len(result),
            "total_metric_value": int(top_countries[metric].sum()),
            "average_metric_value": int(top_countries[metric].mean()),
            "max_metric_value": int(top_countries[metric].max()),
            "min_metric_value": int(top_countries[metric].min()),
            "top_country": {
                "name": top_countries.iloc[0]["Country/Region"],
                "value": int(top_countries.iloc[0][metric])
            } if len(result) > 0 else None
        }
        
        return {
            "status": "success",
            "metric": metric,
            "data": result,
            "total_records": len(result),
            "summary": summary_stats  # ✅ NEW: Summary statistics from backend
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# Existing endpoints remain the same...
@router.get("/countries-summary")
async def get_countries_summary(
    service: GeographicalService = Depends(get_service)
):
    """Get summary statistics for all countries"""
    log.info("GET /geographical/countries-summary called")
    
    try:
        summary = service.get_countries_summary("covid_19_processed.csv")
        
        result = summary.to_dict(orient="records")
        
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
            "total_countries": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/country/{country_name}/details")
async def get_country_details(
    country_name: str,
    service: GeographicalService = Depends(get_service)
):
    """Get detailed statistics for a specific country"""
    log.info(f"GET /geographical/country/{country_name}/details")
    
    try:
        details = service.get_country_details("covid_19_processed.csv", country_name)
        
        return {
            "status": "success",
            "data": details
        }
    
    except ValueError as e:
        log.error(f"Country not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/provinces/{country_name}")
async def get_provinces(
    country_name: str,
    service: GeographicalService = Depends(get_service)
):
    """Get province breakdown for a country"""
    log.info(f"GET /geographical/provinces/{country_name}")
    
    try:
        provinces = service.get_provinces("covid_19_processed.csv", country_name)
        
        result = provinces.to_dict(orient="records")
        
        return {
            "status": "success",
            "country": country_name,
            "data": result,
            "total_provinces": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/compare-countries")
async def compare_countries(
    countries: List[str] = Query(..., description="List of countries to compare"),
    service: GeographicalService = Depends(get_service)
):
    """Compare statistics across multiple countries"""
    log.info(f"GET /geographical/compare-countries?countries={countries}")
    
    try:
        comparison = service.compare_countries("covid_19_processed.csv", countries)
        
        result = comparison.to_dict(orient="records")
        
        # FIX: Handle both datetime objects and strings for Date column
        for record in result:
            if "Date" in record:
                date_value = record["Date"]
                if isinstance(date_value, str):
                    record["Date"] = date_value
                elif hasattr(date_value, 'strftime'):
                    record["Date"] = date_value.strftime("%Y-%m-%d")
                elif isinstance(date_value, (int, float)):
                    record["Date"] = pd.Timestamp(date_value).strftime("%Y-%m-%d")
        
        return {
            "status": "success",
            "countries": countries,
            "data": result
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")