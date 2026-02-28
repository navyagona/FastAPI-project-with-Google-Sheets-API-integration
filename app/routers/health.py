from datetime import datetime
from fastapi import APIRouter
from app.core.config import get_settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    summary="Health Check",
    description="Returns the operational status of the API.",
)
async def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.APP_TITLE,
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
