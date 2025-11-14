# ===================================================================
# File: src/api/routes/comparisons.py
# (File baru dibuat berdasarkan permintaan)
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from src.infrastructure.di.container import get_container
from typing import List

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/comparisons",
    tags=["Comparisons"]
)

@router.get("/timeline-chart", response_class=FileResponse)
async def get_comparison_timeline_chart(
    countries: List[str] = Query(..., description="List of countries to compare"),
    metric: str = Query("Confirmed", description="Metric to compare"),
):
    """
    Generate a timeline chart comparing multiple countries for a specific metric.
    """
    log.info(f"GET /comparisons/timeline-chart?countries={countries}&metric={metric}")
    
    try:
        from src.application.reports.comparative_report_generator import ComparativeReportGenerator
        
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        generator = ComparativeReportGenerator()
        figure = generator.generate_country_comparison_chart(data, countries, metric)
        
        report_id = f"compare_timeline_{metric}_{'_'.join(countries)}.png"
        report_path = container.get_persistence_repository().save_report_image(
            figure,
            report_id
        )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="comparison_timeline_chart.png"
        )
        
    except Exception as e:
        log.error(f"Error generating comparison chart: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/composition-chart", response_class=FileResponse)
async def get_comparison_composition_chart(
    n: int = Query(15, ge=5, le=30, description="Number of countries to show"),
):
    """
    Generate a stacked bar chart showing case composition (Active, Deaths, Recovered)
    for the top N countries.
    """
    log.info(f"GET /comparisons/composition-chart?n={n}")
    
    try:
        from src.application.reports.comparative_report_generator import ComparativeReportGenerator
        from src.application.services.geographical_service import GeographicalService
        
        container = get_container()
        
        # Dapatkan data negara terbaru
        geo_service = GeographicalService(container.get_source_repository())
        country_data = geo_service.get_countries_summary("covid_19_processed.csv")
        
        generator = ComparativeReportGenerator()
        figure = generator.generate_metric_comparison_chart(country_data, n)
        
        report_id = f"compare_composition_top{n}.png"
        report_path = container.get_persistence_repository().save_report_image(
            figure,
            report_id
        )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="comparison_composition_chart.png"
        )
        
    except Exception as e:
        log.error(f"Error generating composition chart: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")