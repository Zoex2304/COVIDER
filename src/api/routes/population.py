# ===================================================================
# File: src/api/routes/population.py
# (File baru untuk fitur populasi)
# ===================================================================

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from src.infrastructure.di.container import get_container
from src.application.services.population_service import PopulationService
import pandas as pd

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/population",
    tags=["Population"]
)

def get_service() -> PopulationService:
    """Mengambil instance PopulationService dari container DI."""
    return get_container().get_population_service()

@router.get("/all")
async def get_all_population(
    page: int = Query(1, ge=1, description="Nomor halaman"),
    page_size: int = Query(20, ge=1, le=100, description="Data per halaman"),
    sort_by: str = Query("population_2024", description="Kolom untuk sorting"),
    sort_order: str = Query("desc", description="Urutan sorting: asc atau desc"),
    service: PopulationService = Depends(get_service)
):
    """
    Mendapatkan data populasi dunia beserta URL bendera,
    dengan paginasi dan sorting.
    """
    log.info(f"GET /population/all?page={page}&page_size={page_size}&sort_by={sort_by}&sort_order={sort_order}")
    
    try:
        # 1. Ambil data lengkap dari service
        pop_data = service.get_all_population_data("world_population_merged.csv")
        
        if pop_data.empty:
            return {
                "status": "success",
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_records": 0,
                    "total_pages": 0
                },
                "data": []
            }

        # 2. Terapkan sorting
        ascending = sort_order.lower() == "asc"
        if sort_by in pop_data.columns:
            pop_data = pop_data.sort_values(sort_by, ascending=ascending)
        else:
            log.warning(f"Kolom sort_by '{sort_by}' tidak ditemukan, menggunakan default.")
            pop_data = pop_data.sort_values("population_2024", ascending=False)
            
        pop_data = pop_data.reset_index(drop=True)

        # 3. Terapkan paginasi
        total_records = len(pop_data)
        total_pages = (total_records + page_size - 1) // page_size
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        paginated_data = pop_data.iloc[start_idx:end_idx]

        # 4. Konversi ke format JSON
        result = paginated_data.to_dict(orient="records")
        
        return {
            "status": "success",
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_records": total_records,
                "total_pages": total_pages,
                "sort_by": sort_by,
                "sort_order": sort_order
            },
            "data": result
        }
    
    except FileNotFoundError as e:
        log.error(f"File data populasi tidak ditemukan: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail="Data populasi tidak ditemukan.")
    
    except Exception as e:
        log.error(f"Error mengambil data populasi: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")