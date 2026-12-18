import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.auth import router as auth_router
from app.api.bike_petrol import bike_router, petrol_router
from app.api.budget_expenses import budget_router, expenses_router
from app.api.history_favourites import favourites_router, history_router
from app.api.journeys import router as journeys_router
from app.api.locations import router as locations_router
from app.api.preferences import router as preferences_router
from app.api.transport import router as transport_router
from app.core.config import get_settings
from app.database.migrations import run_sqlite_migrations
from app.database.seed import seed_database
from app.database.session import Base, SessionLocal, engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("transitiq")

settings = get_settings()


def initialize_database() -> None:
    """Create tables if needed, run non-destructive SQLite migrations, and seed reference data."""
    Base.metadata.create_all(bind=engine)
    run_sqlite_migrations(engine)
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("TransitIQ database initialized and reference data verified.")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "TransitIQ – Smart Mobility & Journey Assistant API. "
        "Supports global place search & reverse geocoding (OpenStreetMap Nominatim/Photon), "
        "complete Hyderabad Metro Rail routing, curated TSRTC/APSRTC bus routes, personal bike mileage & petrol calculations, "
        "city-based petrol rates, optional traffic overlays, travel budgets, and multi-language preferences."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

cors_regex = (
    settings.CORS_ORIGIN_REGEX.strip()
    or (
        r"^https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$"
        if settings.ENVIRONMENT.lower() == "development"
        else r"^https://.*\.streamlit\.app$"
    )
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=cors_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_err = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(loc) for loc in first_err.get("loc", []) if loc != "body")
    msg = first_err.get("msg", "Invalid input provided.")
    detail = f"{field}: {msg}" if field else msg
    logger.warning("Validation error on %s %s: %s", request.method, request.url.path, detail)
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"detail": detail})


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error("Database error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "A database error occurred while processing your request. Please try again."},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected server error occurred. Please try again shortly."},
    )


app.include_router(auth_router)
app.include_router(locations_router)
app.include_router(transport_router)
app.include_router(journeys_router)
app.include_router(bike_router)
app.include_router(petrol_router)
app.include_router(budget_router)
app.include_router(expenses_router)
app.include_router(history_router)
app.include_router(favourites_router)
app.include_router(preferences_router)


@app.get("/", tags=["Health"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
