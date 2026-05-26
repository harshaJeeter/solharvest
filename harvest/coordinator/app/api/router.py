"""Main API router aggregating all sub-routers."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "sol-harvest-coordinator"}
