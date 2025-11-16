# ===================================================================
# File: src/api/main.py
# (File dimodifikasi untuk menambah rute populasi)
# ===================================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import all routers
from .routes import analysis
from .routes import time_series
from .routes import geographical
from .routes import statistics
from .routes import visualizations
from .routes import tables
from .routes import dashboard
# Impor rute baru
from .routes import predictions
from .routes import comparisons
from .routes import advanced_analytics
# Impor rute populasi
from .routes import population

app = FastAPI(
    title="COVID-19 Data Processing API",
    description="Comprehensive RESTful API for processing, analyzing, and visualizing COVID-19 data",
    version="3.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers with API prefix
app.include_router(analysis.router, prefix="/api/v1")
app.include_router(time_series.router, prefix="/api/v1")
app.include_router(geographical.router, prefix="/api/v1")
app.include_router(statistics.router, prefix="/api/v1")
app.include_router(visualizations.router, prefix="/api/v1")
app.include_router(tables.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
# Tambahkan router baru
app.include_router(predictions.router, prefix="/api/v1")
app.include_router(comparisons.router, prefix="/api/v1")
app.include_router(advanced_analytics.router, prefix="/api/v1")
# Tambahkan router populasi
app.include_router(population.router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def read_root():
    return {
        "message": "Welcome to COVID-19 Data Processing API v3.0",
        "version": "3.0.0",
        "status": "operational",
        "features": {
            "data_processing": "Transform and clean raw COVID-19 data",
            "time_series_analysis": "Analyze trends over time",
            "geographical_analysis": "Compare statistics by country/region",
            "statistical_analysis": "Advanced statistical metrics and correlations",
            "visualizations": "Generate comprehensive charts and dashboards",
            "data_tables": "Paginated data access for frontend tables",
            "predictions": "Simple predictive forecasting",
            "comparisons": "Generate comparison charts",
            "population_data": "Get world population and flag data" # Fitur baru
        },
        "endpoints": {
            "analysis": "/api/v1/analysis",
            "time_series": "/api/v1/time-series",
            "geographical": "/api/v1/geographical",
            "statistics": "/api/v1/statistics",
            "visualizations": "/api/v1/visualizations",
            "tables": "/api/v1/tables",
            "dashboard": "/api/v1/dashboard",
            "predictions": "/api/v1/predictions",
            "comparisons": "/api/v1/comparisons",
            "population": "/api/v1/population/all" # Endpoint baru
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "version": "3.0.0"
    }


@app.get("/api/v1/info", tags=["Info"])
async def api_info():
    """Get detailed API information"""
    return {
        "api_version": "3.0.0",
        "endpoints": {
            "Analysis": {
                "POST /api/v1/analysis/process-raw-data": "Process raw COVID-19 data",
                "GET /api/v1/analysis/global-report-image": "Generate global summary report"
            },
            "Time Series": {
                "GET /api/v1/time-series/global": "Get global timeline",
                "GET /api/v1/time-series/country/{country}": "Get country timeline",
                "GET /api/v1/time-series/daily-statistics": "Get daily statistics",
                "GET /api/v1/time-series/date-range": "Get date range"
            },
            "Geographical": {
                "GET /api/v1/geographical/countries-summary": "Get all countries summary",
                "GET /api/v1/geographical/top-countries": "Get top N countries",
                "GET /api/v1/geographical/country/{country}/details": "Get country details",
                "GET /api/v1/geographical/provinces/{country}": "Get province breakdown",
                "GET /api/v1/geographical/compare-countries": "Compare countries"
            },
            "Statistics": {
                "GET /api/v1/statistics/global-metrics": "Get global metrics",
                "GET /api/v1/statistics/mortality-rates": "Get mortality rates",
                "GET /api/v1/statistics/recovery-rates": "Get recovery rates",
                "GET /api/v1/statistics/correlation-matrix": "Get correlation matrix",
                "GET /api/v1/statistics/distribution-stats": "Get distribution statistics",
                "GET /api/v1/statistics/outliers": "Identify outliers"
            },
            "Visualizations": {
                "GET /api/v1/visualizations/time-series-chart": "Time series chart",
                "GET /api/v1/visualizations/geographical-chart": "Geographical chart",
                "GET /api/v1/visualizations/dashboard": "Comprehensive dashboard",
                "GET /api/v1/visualizations/top-countries-chart": "Top countries chart",
                "GET /api/v1/visualizations/comparison-chart": "Country comparison chart",
                "GET /api/v1/visualizations/correlation-heatmap": "Correlation heatmap"
            },
            "Tables": {
                "GET /api/v1/tables/all-data": "Get paginated data",
                "GET /api/v1/tables/countries-list": "Get countries list",
                "GET /api/v1/tables/daily-summary": "Get daily summary",
                "GET /api/v1/tables/country-timeline/{country}": "Get country timeline"
            },
            "Dashboard": {
                "GET /api/v1/dashboard/summary": "Get dashboard summary",
                "GET /api/v1/dashboard/kpis": "Get KPIs",
                "GET /api/v1/dashboard/recent-updates": "Get recent updates"
            },
            "Predictions": {
                "GET /api/v1/predictions/country/{country_name}": "Get case predictions"
            },
            "Comparisons": {
                "GET /api/v1/comparisons/timeline-chart": "Get country comparison timeline chart",
                "GET /api/v1/comparisons/composition-chart": "Get case composition chart"
            },
            # Penambahan info endpoint baru
            "Population": {
                "GET /api/v1/population/all": "Get paginated world population data with flags"
            }
        }
    }