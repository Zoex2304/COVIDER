# ===================================================================
# File: src/api/routes/tables.py
# FIXED: Date serialization and NaN handling
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from src.infrastructure.di.container import get_container
import pandas as pd
import numpy as np

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/tables",
    tags=["Tables"]
)


def safe_date_convert(date_obj):
    """Safely convert date to string."""
    if date_obj is None or pd.isna(date_obj):
        return None
    if isinstance(date_obj, str):
        return date_obj
    if hasattr(date_obj, 'strftime'):
        return date_obj.strftime("%Y-%m-%d %H:%M:%S")
    try:
        return pd.Timestamp(date_obj).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(date_obj)


def clean_record(record: dict) -> dict:
    """Clean a record by replacing NaN with None and converting dates."""
    cleaned = {}
    for key, value in record.items():
        # Handle NaN values
        if isinstance(value, float) and (np.isnan(value) or np.isinf(value)):
            cleaned[key] = None
        # Handle date columns
        elif 'date' in key.lower() or 'update' in key.lower():
            cleaned[key] = safe_date_convert(value)
        else:
            cleaned[key] = value
    return cleaned


@router.get("/all-data")
async def get_all_data(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(100, ge=10, le=1000, description="Records per page"),
    sort_by: str = Query("Confirmed", description="Column to sort by"),
    sort_order: str = Query("desc", description="Sort order: asc or desc")
):
    """Get paginated data for tables"""
    log.info(f"GET /tables/all-data?page={page}&page_size={page_size}")
    
    try:
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        # Get latest data per country
        latest = data.sort_values("ObservationDate").groupby("Country/Region").tail(1)
        
        # Sort
        ascending = sort_order.lower() == "asc"
        if sort_by in latest.columns:
            latest = latest.sort_values(sort_by, ascending=ascending)
        
        # Paginate
        total_records = len(latest)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        paginated = latest.iloc[start_idx:end_idx]
        
        # Convert to dict and clean
        result = paginated.to_dict(orient="records")
        result = [clean_record(record) for record in result]
        
        return {
            "status": "success",
            "data": result,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_records": total_records,
                "total_pages": (total_records + page_size - 1) // page_size
            }
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/countries-list")
async def get_countries_list():
    """Get list of all countries in dataset"""
    log.info("GET /tables/countries-list called")
    
    try:
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        countries = sorted(data["Country/Region"].unique().tolist())
        
        return {
            "status": "success",
            "countries": countries,
            "total_countries": len(countries)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/daily-summary")
async def get_daily_summary(
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format")
):
    """Get summary for a specific date"""
    log.info(f"GET /tables/daily-summary?date={date}")
    
    try:
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        if date:
            target_date = pd.to_datetime(date)
            daily_data = data[data["ObservationDate"] == target_date]
        else:
            # Get latest date
            latest_date = data["ObservationDate"].max()
            daily_data = data[data["ObservationDate"] == latest_date]
            
            # FIXED: Safe date conversion
            if isinstance(latest_date, str):
                date = latest_date
            elif hasattr(latest_date, 'strftime'):
                date = latest_date.strftime("%Y-%m-%d")
            else:
                date = pd.Timestamp(latest_date).strftime("%Y-%m-%d")
        
        if daily_data.empty:
            raise HTTPException(status_code=404, detail="No data for specified date")
        
        summary = daily_data.groupby("Country/Region").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index()
        
        result = summary.to_dict(orient="records")
        result = [clean_record(record) for record in result]
        
        return {
            "status": "success",
            "date": date,
            "data": result,
            "total_countries": len(result)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/country-timeline/{country_name}")
async def get_country_timeline_table(
    country_name: str
):
    """Get full timeline data for a country (for tables)"""
    log.info(f"GET /tables/country-timeline/{country_name}")
    
    try:
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        country_data = data[data["Country/Region"] == country_name]
        
        if country_data.empty:
            raise HTTPException(status_code=404, detail=f"No data for country: {country_name}")
        
        timeline = country_data.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum",
            "Active": "sum"
        }).reset_index().sort_values("ObservationDate", ascending=False)
        
        result = timeline.to_dict(orient="records")
        
        # FIXED: Clean records with safe date conversion
        result = [clean_record(record) for record in result]
        
        return {
            "status": "success",
            "country": country_name,
            "data": result,
            "total_records": len(result)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")