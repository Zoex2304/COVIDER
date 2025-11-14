# File: src/api/main.py

from fastapi import FastAPI
from .routes import analysis

app = FastAPI(
    title="COVID-19 Data Processing API",
    description="RESTful API for processing and visualizing COVID-19 data with clean architecture.",
    version="2.0.0",
)

# Include routers
app.include_router(analysis.router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def read_root():
    """
    Root endpoint for health check.

    Returns:
        dict: Welcome message confirming API is running
    """
    return {
        "message": "Selamat datang di COVID-19 Data Processing API",
        "version": "2.0.0",
        "status": "operational",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Health status of the API
    """
    return {"status": "healthy"}
