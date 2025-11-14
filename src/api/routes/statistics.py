# File: src/api/routes/statistics.py
# (Refactored for proper dependency injection testability)

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from src.application.services.statistics_service import StatisticsService
from src.infrastructure.di.container import get_container

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/statistics",
    tags=["Statistics"]
)


class StatisticsServiceDependency:
    """Dependency provider for StatisticsService that can be overridden in tests."""
    
    def __call__(self) -> StatisticsService:
        container = get_container()
        return container.get_statistics_service()


# Create singleton instance that can be replaced in tests
_service_dependency = StatisticsServiceDependency()


def get_service() -> StatisticsService:
    """Wrapper that delegates to the dependency instance."""
    return _service_dependency()


@router.get("/global-metrics")
async def get_global_metrics(
    service: StatisticsService = Depends(get_service)
):
    """Get comprehensive global statistical metrics"""
    log.info("GET /statistics/global-metrics called")
    
    try:
        metrics = service.get_global_metrics("covid_19_processed.csv")
        
        return {
            "status": "success",
            "data": metrics
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/mortality-rates")
async def get_mortality_rates(
    service: StatisticsService = Depends(get_service)
):
    """Get mortality rates by country"""
    log.info("GET /statistics/mortality-rates called")
    
    try:
        rates = service.get_mortality_rates("covid_19_processed.csv")
        
        result = rates.to_dict(orient="records")
        
        return {
            "status": "success",
            "data": result,
            "total_countries": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/recovery-rates")
async def get_recovery_rates(
    service: StatisticsService = Depends(get_service)
):
    """Get recovery rates by country"""
    log.info("GET /statistics/recovery-rates called")
    
    try:
        rates = service.get_recovery_rates("covid_19_processed.csv")
        
        result = rates.to_dict(orient="records")
        
        return {
            "status": "success",
            "data": result,
            "total_countries": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/correlation-matrix")
async def get_correlation_matrix(
    service: StatisticsService = Depends(get_service)
):
    """Get correlation matrix between metrics"""
    log.info("GET /statistics/correlation-matrix called")
    
    try:
        correlation = service.get_correlation_matrix("covid_19_processed.csv")
        
        # Convert to nested dict for JSON
        result = correlation.to_dict()
        
        return {
            "status": "success",
            "data": result,
            "metrics": list(correlation.columns)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/distribution-stats")
async def get_distribution_stats(
    metric: str = Query("Confirmed", description="Metric to analyze"),
    service: StatisticsService = Depends(get_service)
):
    """Get distribution statistics for a metric"""
    log.info(f"GET /statistics/distribution-stats?metric={metric}")
    
    try:
        stats = service.get_distribution_stats("covid_19_processed.csv", metric)
        
        return {
            "status": "success",
            "data": stats
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/outliers")
async def get_outliers(
    metric: str = Query("Confirmed", description="Metric to analyze"),
    service: StatisticsService = Depends(get_service)
):
    """Identify statistical outliers"""
    log.info(f"GET /statistics/outliers?metric={metric}")
    
    try:
        outliers = service.get_outliers("covid_19_processed.csv", metric)
        
        result = outliers.to_dict(orient="records")
        
        return {
            "status": "success",
            "metric": metric,
            "data": result,
            "total_outliers": len(result)
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")