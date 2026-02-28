from fastapi import Depends
from app.core.config import get_settings, Settings
from app.services.sheets_service import SheetsService

# Module-level singleton — built once on first request
_sheets_service: SheetsService | None = None


def get_sheets_service(settings: Settings = Depends(get_settings)) -> SheetsService:
    """
    FastAPI dependency that returns a singleton SheetsService.
    Initialized lazily on the first request and reused across all subsequent requests.
    """
    global _sheets_service
    if _sheets_service is None:
        _sheets_service = SheetsService(
            credentials_file=settings.GOOGLE_CREDENTIALS_FILE,
            spreadsheet_id=settings.SPREADSHEET_ID,
        )
    return _sheets_service
