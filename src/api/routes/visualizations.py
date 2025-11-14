# File: src/api/routes/visualizations.py

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from typing import List
from src.application.services.visualization_service import VisualizationService
from src.infrastructure.di.container import get_container

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/visualizations",
    tags=["Visualizations"]
)


def get_service() -> VisualizationService:
    container = get_container()
    return VisualizationService(
        container.get_source_repository(),
        container.get_persistence_repository()
    )


@router.get("/time-series-chart", response_class=FileResponse)
async def get_time_series_chart(
    service: VisualizationService = Depends(get_service)
):
    """Generate and return time series chart"""
    log.info("GET /visualizations/time-series-chart called")
    
    try:
        report_path = service.generate_time_series_chart(
            "covid_19_processed.csv",
            "time_series_chart.png"
        )
        
        if not report_path.exists():
            raise HTTPException(status_code=500, detail="Chart generation failed")
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="time_series_chart.png"
        )
    
    except FileNotFoundError as e:
        log.error(f"Data not found: {e}")
        raise HTTPException(status_code=404, detail="Data not found")
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/geographical-chart", response_class=FileResponse)
async def get_geographical_chart(
    n: int = Query(20, ge=5, le=50, description="Number of countries to show"),
    service: VisualizationService = Depends(get_service)
):
    """Generate and return geographical chart"""
    log.info(f"GET /visualizations/geographical-chart?n={n}")
    
    try:
        report_path = service.generate_geographical_chart(
            "covid_19_processed.csv",
            f"geographical_chart_top{n}.png",
            n=n
        )
        
        if not report_path.exists():
            raise HTTPException(status_code=500, detail="Chart generation failed")
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename=f"geographical_chart_top{n}.png"
        )
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/dashboard", response_class=FileResponse)
async def get_dashboard(
    service: VisualizationService = Depends(get_service)
):
    """Generate and return comprehensive dashboard"""
    log.info("GET /visualizations/dashboard called")
    
    try:
        report_path = service.generate_dashboard(
            "covid_19_processed.csv",
            "dashboard.png"
        )
        
        if not report_path.exists():
            raise HTTPException(status_code=500, detail="Dashboard generation failed")
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="dashboard.png"
        )
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/top-countries-chart", response_class=FileResponse)
async def get_top_countries_chart(
    metric: str = Query("Confirmed", description="Metric to display"),
    n: int = Query(20, ge=5, le=50),
    service: VisualizationService = Depends(get_service)
):
    """Generate top countries bar chart"""
    log.info(f"GET /visualizations/top-countries-chart?metric={metric}&n={n}")
    
    try:
        from src.application.services.geographical_service import GeographicalService
        from src.application.reports.geographical_report_generator import GeographicalReportGenerator
        
        container = get_container()
        geo_service = GeographicalService(container.get_source_repository())
        countries = geo_service.get_top_countries("covid_19_processed.csv", metric, n)
        
        generator = GeographicalReportGenerator()
        figure = generator.generate_top_countries_chart(countries, n, metric)
        
        report_path = container.get_persistence_repository().save_report_image(
            figure,
            f"top_{n}_{metric}.png"
        )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename=f"top_{n}_{metric}.png"
        )
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/comparison-chart", response_class=FileResponse)
async def get_comparison_chart(
    countries: List[str] = Query(..., description="Countries to compare"),
    metric: str = Query("Confirmed", description="Metric to compare"),
    service: VisualizationService = Depends(get_service)
):
    """Generate country comparison timeline chart"""
    log.info(f"GET /visualizations/comparison-chart?countries={countries}")
    
    try:
        from src.application.reports.time_series_report_generator import TimeSeriesReportGenerator
        
        container = get_container()
        data = container.get_source_repository().load_processed_data("covid_19_processed.csv")
        
        generator = TimeSeriesReportGenerator()
        figure = generator.generate_country_comparison_timeline(data, countries, metric)
        
        report_path = container.get_persistence_repository().save_report_image(
            figure,
            f"comparison_{'_'.join(countries)}.png"
        )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename=f"comparison_chart.png"
        )
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/correlation-heatmap", response_class=FileResponse)
async def get_correlation_heatmap(
    service: VisualizationService = Depends(get_service)
):
    """Generate correlation heatmap"""
    log.info("GET /visualizations/correlation-heatmap")
    
    try:
        from src.application.services.statistics_service import StatisticsService
        from src.application.reports.statistical_report_generator import StatisticalReportGenerator
        
        container = get_container()
        stats_service = StatisticsService(container.get_source_repository())
        correlation = stats_service.get_correlation_matrix("covid_19_processed.csv")
        
        generator = StatisticalReportGenerator()
        figure = generator.generate_correlation_heatmap(correlation)
        
        report_path = container.get_persistence_repository().save_report_image(
            figure,
            "correlation_heatmap.png"
        )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="correlation_heatmap.png"
        )
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")