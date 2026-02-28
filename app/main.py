from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.routers import health, sheets


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle handler."""
    settings = get_settings()
    print(f"\n{'='*55}")
    print(f"  {settings.APP_TITLE}  v{settings.APP_VERSION}")
    print(f"  Spreadsheet ID : {settings.SPREADSHEET_ID or '⚠ NOT SET'}")
    print(f"  Credentials    : {settings.GOOGLE_CREDENTIALS_FILE}")
    print(f"  Swagger UI     : http://127.0.0.1:8000/docs")
    print(f"  ReDoc          : http://127.0.0.1:8000/redoc")
    print(f"{'='*55}\n")
    yield
    print("\nShutting down...")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_TITLE,
        version=settings.APP_VERSION,
        description=settings.APP_DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Global Exception Handler ──────────────────────────────
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"success": False, "detail": str(exc)},
        )

    # ── Routers ───────────────────────────────────────────────
    app.include_router(health.router)
    app.include_router(sheets.router)

    # ── Root redirect info ────────────────────────────────────
    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "message": f"Welcome to {settings.APP_TITLE}",
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
        }

    return app


app = create_app()
