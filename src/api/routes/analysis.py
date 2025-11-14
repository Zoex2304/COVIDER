# File: src/api/routes/analysis.py

import logging
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from src.domain.services import DataProcessingService, ReportingService
from src.infrastructure.di.container import get_container

# Setup logger
log = logging.getLogger(__name__)

# Create router
router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)


def get_processing_service() -> DataProcessingService:
    """
    Dependency provider for DataProcessingService.
    
    FastAPI will call this function to inject the service into endpoints.
    This is proper dependency injection - the endpoint depends on the
    abstraction (DataProcessingService), not the concrete implementation.
    """
    container = get_container()
    return container.get_data_processing_service()


def get_reporting_service() -> ReportingService:
    """
    Dependency provider for ReportingService.
    
    Similarly, this provides the reporting service abstraction.
    """
    container = get_container()
    return container.get_reporting_service()


@router.post("/process-raw-data", status_code=201)
async def process_raw_data(
    service: DataProcessingService = Depends(get_processing_service)
):
    """
    Endpoint to trigger data preprocessing.
    
    Delegates all work to the service layer. The endpoint is just
    a thin adapter that translates HTTP concerns into domain operations.
    """
    log.info("POST /process-raw-data called")
    
    try:
        # Delegate to service with default file names
        output_path = service.process_raw_data(
            source_id="covid_19_data.csv",
            target_id="covid_19_processed.csv"
        )
        
        return {
            "message": "Data preprocessing completed successfully",
            "processed_file_path": str(output_path)
        }
    
    except FileNotFoundError as e:
        log.error(f"File not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    
    except ValueError as e:
        log.error(f"Invalid data: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    
    except Exception as e:
        log.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")



@router.get("/global-report-image", response_class=FileResponse)
async def get_global_report_image(
    service: ReportingService = Depends(get_reporting_service)
):
    """
    Endpoint to generate and return a global summary report image.
    
    Delegates all work to the service layer.
    """
    log.info("GET /global-report-image called")
    
    try:
        # Delegate to service with default file names
        report_path = service.generate_global_report(
            data_id="covid_19_processed.csv",
            report_id="global_summary_report.png"
        )
        
        # Verify file exists before returning
        if not report_path.exists():
            log.error(f"Report file not found: {report_path}")
            raise HTTPException(
                status_code=500,
                detail="Report generation failed"
            )
        
        return FileResponse(
            report_path,
            media_type="image/png",
            filename="global_summary_report.png"
        )
    
    except FileNotFoundError as e:
        log.error(f"Processed data not found: {e}")
        raise HTTPException(
            status_code=404,
            detail="Processed data not found. Please run /process-raw-data first."
        )
    
    except ValueError as e:
        log.error(f"Invalid data: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    
    except Exception as e:
        log.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")