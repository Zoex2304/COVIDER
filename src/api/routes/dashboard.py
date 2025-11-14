# ===================================================================
# File: src/api/routes/dashboard.py
# FIXED: Date arithmetic and serialization
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Depends
from src.infrastructure.di.container import get_container
import pandas as pd
from src.application.services.statistics_service import StatisticsService
from src.application.services.geographical_service import GeographicalService
from src.application.services.time_series_service import TimeSeriesService
from src.domain.repositories import DataSourceRepository


log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


def get_stats_service() -> StatisticsService:
    return get_container().get_statistics_service()


def get_geo_service() -> GeographicalService:
    return get_container().get_geographical_service()


def get_ts_service() -> TimeSeriesService:
    return get_container().get_time_series_service()


def get_source_repo() -> DataSourceRepository:
    return get_container().get_source_repository()


def safe_date_convert(date_obj):
    """Safely convert date to string."""
    if date_obj is None or pd.isna(date_obj):
        return None
    if isinstance(date_obj, str):
        return date_obj
    if hasattr(date_obj, 'strftime'):
        return date_obj.strftime("%Y-%m-%d")
    try:
        return pd.Timestamp(date_obj).strftime("%Y-%m-%d")
    except Exception:
        return str(date_obj)


@router.get("/summary")
async def get_dashboard_summary(
    stats_service: StatisticsService = Depends(get_stats_service),
    geo_service: GeographicalService = Depends(get_geo_service),
    repo: DataSourceRepository = Depends(get_source_repo)
):
    """Get comprehensive dashboard summary"""
    log.info("GET /dashboard/summary called")
    
    try:
        global_metrics = stats_service.get_global_metrics("covid_19_processed.csv")
        top_countries = geo_service.get_top_countries("covid_19_processed.csv", n=10)
        
        # FIXED: Load data and get date range safely
        data = repo.load_processed_data("covid_19_processed.csv")
        
        # Ensure ObservationDate is datetime
        if not pd.api.types.is_datetime64_any_dtype(data["ObservationDate"]):
            data["ObservationDate"] = pd.to_datetime(data["ObservationDate"])
        
        start_date = data["ObservationDate"].min()
        end_date = data["ObservationDate"].max()
        total_days = (end_date - start_date).days
        
        return {
            "status": "success",
            "global_metrics": global_metrics,
            "top_countries": top_countries.to_dict(orient="records")[:10],
            "date_range": {
                "start": safe_date_convert(start_date),
                "end": safe_date_convert(end_date),
                "days": int(total_days)
            }
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/kpis")
async def get_kpis(
    stats_service: StatisticsService = Depends(get_stats_service)
):
    """Get Key Performance Indicators"""
    log.info("GET /dashboard/kpis called")
    
    try:
        metrics = stats_service.get_global_metrics("covid_19_processed.csv")
        
        kpis = [
            {
                "label": "Total Confirmed",
                "value": metrics["total_confirmed"],
                "format": "number",
                "color": "#3498db"
            },
            {
                "label": "Total Deaths",
                "value": metrics["total_deaths"],
                "format": "number",
                "color": "#e74c3c"
            },
            {
                "label": "Total Recovered",
                "value": metrics["total_recovered"],
                "format": "number",
                "color": "#2ecc71"
            },
            {
                "label": "Active Cases",
                "value": metrics["total_active"],
                "format": "number",
                "color": "#f39c12"
            },
            {
                "label": "Case Fatality Rate",
                "value": metrics["global_cfr"],
                "format": "percentage",
                "color": "#e74c3c"
            },
            {
                "label": "Recovery Rate",
                "value": metrics["global_recovery_rate"],
                "format": "percentage",
                "color": "#2ecc71"
            }
        ]
        
        return {
            "status": "success",
            "kpis": kpis,
            "last_updated": metrics["as_of_date"]
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/recent-updates")
async def get_recent_updates(
    repo: DataSourceRepository = Depends(get_source_repo)
):
    """Get recent data updates"""
    log.info("GET /dashboard/recent-updates called")
    
    try:
        data = repo.load_processed_data("covid_19_processed.csv")
        
        # FIXED: Ensure ObservationDate is datetime
        if not pd.api.types.is_datetime64_any_dtype(data["ObservationDate"]):
            data["ObservationDate"] = pd.to_datetime(data["ObservationDate"])
        
        # Get last 7 days
        latest_date = data["ObservationDate"].max()
        week_ago = latest_date - pd.Timedelta(days=7)
        
        recent = data[data["ObservationDate"] > week_ago]
        
        daily_totals = recent.groupby("ObservationDate").agg({
            "Confirmed": "sum",
            "Deaths": "sum",
            "Recovered": "sum"
        }).reset_index().sort_values("ObservationDate", ascending=False)
        
        result = daily_totals.to_dict(orient="records")
        
        # FIXED: Convert dates safely
        for record in result:
            if "ObservationDate" in record:
                record["ObservationDate"] = safe_date_convert(record["ObservationDate"])
        
        return {
            "status": "success",
            "data": result
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")