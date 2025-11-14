# ===================================================================
# File: src/api/routes/advanced_analytics.py
# API routes for advanced analytics
# ===================================================================

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from src.infrastructure.di.container import get_container
from typing import List

import logging
log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/advanced-analytics",
    tags=["Advanced Analytics"]
)


def get_service():
    """Get advanced analytics service instance."""
    return get_container().get_advanced_analytics_service()


@router.get("/anomalies")
async def get_anomalies(
    metric: str = Query("Confirmed", description="Metric to analyze"),
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Detect anomalies using Isolation Forest algorithm.
    
    Returns countries with unusual patterns in their epidemic data.
    """
    log.info(f"GET /anomalies?metric={metric}&format={format}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_anomaly_plot("covid_19_processed.csv", metric)
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"anomalies_{metric}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        anomalies = service.detect_anomalies("covid_19_processed.csv", metric)
        return {
            "status": "success",
            "metric": metric,
            "anomalies": anomalies[anomalies["IsAnomaly"]].to_dict(orient="records"),
            "total_anomalies": int(anomalies["IsAnomaly"].sum())
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/epidemic-waves/{country}")
async def get_epidemic_waves(
    country: str,
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Identify epidemic waves using peak detection.
    
    Detects multiple waves/surges in the epidemic timeline.
    """
    log.info(f"GET /epidemic-waves/{country}?format={format}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_waves_plot("covid_19_processed.csv", country)
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"waves_{country}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        waves = service.analyze_epidemic_waves("covid_19_processed.csv", country)
        peaks = waves[waves["IsPeak"]]
        troughs = waves[waves["IsTrough"]]
        
        return {
            "status": "success",
            "country": country,
            "num_waves": len(peaks),
            "peaks": peaks.to_dict(orient="records"),
            "troughs": troughs.to_dict(orient="records")
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reproduction-number/{country}")
async def get_reproduction_number(
    country: str,
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Calculate effective reproduction number (R_t).
    
    R_t > 1 indicates growing epidemic, R_t < 1 indicates declining.
    """
    log.info(f"GET /reproduction-number/{country}?format={format}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_rt_plot("covid_19_processed.csv", country)
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"rt_{country}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        rt_data = service.calculate_reproduction_number("covid_19_processed.csv", country)
        
        # Get latest R_t
        latest = rt_data.iloc[-1]
        current_rt = float(latest["R_t_Smoothed"])
        
        return {
            "status": "success",
            "country": country,
            "current_rt": current_rt,
            "status_text": "Growing" if current_rt > 1 else "Declining",
            "timeline": rt_data.to_dict(orient="records")
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clustering")
async def get_clustering(
    n_clusters: int = Query(5, ge=2, le=10, description="Number of clusters"),
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Cluster countries by epidemic characteristics.
    
    Groups countries with similar epidemic patterns.
    """
    log.info(f"GET /clustering?n_clusters={n_clusters}&format={format}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_cluster_plot("covid_19_processed.csv", n_clusters)
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"clusters_{n_clusters}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        clusters = service.perform_clustering("covid_19_processed.csv", n_clusters)
        return {
            "status": "success",
            "n_clusters": n_clusters,
            "clusters": clusters["clusters"],
            "inertia": clusters["inertia"]
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/correlation-network")
async def get_correlation_network(
    threshold: float = Query(0.7, ge=0.0, le=1.0, description="Correlation threshold")
):
    """
    Build correlation network between countries.
    
    Creates a network graph showing countries with similar case trends.
    """
    log.info(f"GET /correlation-network?threshold={threshold}")
    
    try:
        service = get_service()
        network = service.build_correlation_network("covid_19_processed.csv", threshold)
        
        return {
            "status": "success",
            "threshold": threshold,
            "num_nodes": len(network["nodes"]),
            "num_edges": len(network["edges"]),
            "network": network
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lag-correlation")
async def get_lag_correlation(
    country1: str = Query(..., description="First country"),
    country2: str = Query(..., description="Second country"),
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Calculate time-lagged cross-correlation.
    
    Identifies if one country's epidemic follows another with a time delay.
    """
    log.info(f"GET /lag-correlation?country1={country1}&country2={country2}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_lag_correlation_plot(
                "covid_19_processed.csv",
                country1,
                country2
            )
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"lag_{country1}_{country2}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        lag_data = service.calculate_lag_correlation(
            "covid_19_processed.csv",
            country1,
            country2
        )
        
        # Find maximum correlation
        max_idx = lag_data["Correlation"].abs().idxmax()
        max_lag = int(lag_data.loc[max_idx, "Lag"])
        max_corr = float(lag_data.loc[max_idx, "Correlation"])
        
        return {
            "status": "success",
            "country1": country1,
            "country2": country2,
            "max_correlation": max_corr,
            "optimal_lag_days": max_lag,
            "lag_data": lag_data.to_dict(orient="records")
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/resilience")
async def get_resilience(
    top_n: int = Query(20, ge=5, le=50, description="Number of countries"),
    format: str = Query("json", description="Response format: json or chart")
):
    """
    Calculate epidemic resilience index.
    
    Measures how well countries are managing the epidemic based on
    recovery rates and mortality rates.
    """
    log.info(f"GET /resilience?top_n={top_n}&format={format}")
    
    try:
        service = get_service()
        
        if format == "chart":
            figure = service.generate_resilience_plot("covid_19_processed.csv", top_n)
            container = get_container()
            report_path = container.get_persistence_repository().save_report_image(
                figure,
                f"resilience_top{top_n}.png"
            )
            return FileResponse(report_path, media_type="image/png")
        
        # JSON format
        resilience = service.calculate_resilience("covid_19_processed.csv")
        
        return {
            "status": "success",
            "top_countries": resilience.head(top_n).to_dict(orient="records"),
            "bottom_countries": resilience.tail(10).to_dict(orient="records")
        }
    
    except Exception as e:
        log.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))