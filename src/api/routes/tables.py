# ===================================================================
# File: src/api/routes/tables.py
# (Refaktor besar-besaran untuk menggunakan TableService)
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from src.infrastructure.di.container import get_container
from src.application.services.table_service import TableService
import pandas as pd
import numpy as np

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/tables",
    tags=["Tables"]
)

# --- Helper ---

def get_service() -> TableService:
    """Mengambil instance TableService dari container DI."""
    return get_container().get_table_service()

def safe_date_convert(date_obj):
    """Safely convert date to string."""
    if date_obj is None or pd.isna(date_obj):
        return None
    if isinstance(date_obj, str):
        return date_obj
    if hasattr(date_obj, 'strftime'):
        # Gunakan format yang konsisten
        return date_obj.strftime("%Y-%m-%d %H:%M:%S")
    try:
        return pd.Timestamp(date_obj).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(date_obj)

def clean_record(record: dict) -> dict:
    """Clean a record by replacing NaN/NaT with None and converting dates."""
    cleaned = {}
    for key, value in record.items():
        if pd.isna(value) or (isinstance(value, float) and (np.isnan(value) or np.isinf(value))):
            cleaned[key] = None
        elif 'date' in key.lower() or 'update' in key.lower():
            cleaned[key] = safe_date_convert(value)
        else:
            cleaned[key] = value
    return cleaned

# --- Endpoints ---

@router.get("/all-data")
async def get_all_data(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(100, ge=10, le=1000, description="Records per page"),
    sort_by: str = Query("Confirmed", description="Column to sort by"),
    sort_order: str = Query("desc", description="Sort order: asc or desc"),
    service: TableService = Depends(get_service)
):
    """
    Get paginated data for tables, now integrated with population data.
    """
    log.info(f"GET /tables/all-data?page={page}&page_size={page_size}")
    
    try:
        # Delegasikan logika ke service
        result = service.get_paginated_all_data(
            page, page_size, sort_by, sort_order
        )
        
        # Bersihkan data untuk respons JSON
        result["data"] = [clean_record(record) for record in result["data"]]
        
        return {
            "status": "success",
            "data": result["data"],
            "pagination": result["pagination"]
        }
    
    except FileNotFoundError as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/countries-list")
async def get_countries_list(
    service: TableService = Depends(get_service)
):
    """Get list of all countries in dataset"""
    log.info("GET /tables/countries-list called")
    
    try:
        # Delegasikan logika ke service
        countries = service.get_countries_list()
        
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
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    service: TableService = Depends(get_service)
):
    """
    Get summary for a specific date, now integrated with population data.
    """
    log.info(f"GET /tables/daily-summary?date={date}")
    
    try:
        # Delegasikan logika ke service
        summary_df = service.get_daily_summary(date)
        
        # Ambil tanggal dari DataFrame (service menambahkannya)
        summary_date = summary_df['date_summary'].iloc[0] if not summary_df.empty else date
        summary_df = summary_df.drop(columns=['date_summary'], errors='ignore')

        result = summary_df.to_dict(orient="records")
        result = [clean_record(record) for record in result]
        
        return {
            "status": "success",
            "date": summary_date,
            "data": result,
            "total_countries": len(result)
        }
    
    except ValueError as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))
    except FileNotFoundError as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/country-timeline/{country_name}")
async def get_country_timeline_table(
    country_name: str,
    service: TableService = Depends(get_service)
):
    """
    Get full timeline data for a country, now integrated with population data.
    """
    log.info(f"GET /tables/country-timeline/{country_name}")
    
    try:
        # Delegasikan logika ke service
        timeline_df = service.get_country_timeline_table(country_name)
        
        result = timeline_df.to_dict(orient="records")
        
        # Helper 'clean_record' sudah menangani konversi tanggal
        result = [clean_record(record) for record in result]
        
        return {
            "status": "success",
            "country": country_name,
            "data": result,
            "total_records": len(result)
        }
    
    except ValueError as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))
    except FileNotFoundError as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")