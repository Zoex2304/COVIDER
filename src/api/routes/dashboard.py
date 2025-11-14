# ===================================================================
# File: src/api/routes/dashboard.py
# (Diperbarui untuk menggunakan Dependency Injection)
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Depends
from src.infrastructure.di.container import get_container
import pandas as pd
# PERBAIKAN: Impor service di level atas
from src.application.services.statistics_service import StatisticsService
from src.application.services.geographical_service import GeographicalService
from src.application.services.time_series_service import TimeSeriesService
from src.domain.repositories import DataSourceRepository


log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

# PERBAIKAN: Buat 'depends' untuk setiap service
def get_stats_service() -> StatisticsService:
    return get_container().get_statistics_service()

def get_geo_service() -> GeographicalService:
    return get_container().get_geographical_service()

def get_ts_service() -> TimeSeriesService:
    return get_container().get_time_series_service()

def get_source_repo() -> DataSourceRepository:
    return get_container().get_source_repository()


@router.get("/summary")
async def get_dashboard_summary(
    stats_service: StatisticsService = Depends(get_stats_service),
    geo_service: GeographicalService = Depends(get_geo_service),
    ts_service: TimeSeriesService = Depends(get_ts_service)
):
    """Get comprehensive dashboard summary"""
    log.info("GET /dashboard/summary called")
    
    try:
        # PERBAIKAN: Gunakan service yang di-inject
        global_metrics = stats_service.get_global_metrics("covid_19_processed.csv")
        top_countries = geo_service.get_top_countries("covid_19_processed.csv", n=10)
        date_range = ts_service.get_time_range("covid_19_processed.csv")
        
        return {
            "status": "success",
            "global_metrics": global_metrics,
            "top_countries": top_countries.to_dict(orient="records")[:10],
            "date_range": {
                "start": date_range["start_date"].strftime("%Y-%m-%d"),
                "end": date_range["end_date"].strftime("%Y-%m-%d"),
                "days": date_range["total_days"]
            }
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/kpis")
async def get_kpis(
    stats_service: StatisticsService = Depends(get_stats_service)
):
    """Get Key Performance Indicators"""
    log.info("GET /dashboard/kpis called")
    
    try:
        # PERBAIKAN: Gunakan service yang di-inject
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
        # PERBAIKAN: Gunakan repo yang di-inject
        data = repo.load_processed_data("covid_19_processed.csv")
        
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
        
        for record in result:
            if "ObservationDate" in record:
                record["ObservationDate"] = record["ObservationDate"].strftime("%Y-%m-%d")
        
        return {
            "status": "success",
            "data": result
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")