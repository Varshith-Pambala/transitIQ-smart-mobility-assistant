from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.bike_petrol import bike_router, petrol_router
from app.api.budget_expenses import budget_router, expenses_router
from app.api.history_favourites import favourites_router, history_router
from app.api.journeys import router as journeys_router
from app.api.locations import router as locations_router
from app.api.preferences import router as preferences_router
from app.api.transport import router as transport_router
from app.core.config import get_settings
from app.database.seed import seed_database
from app.database.session import Base, SessionLocal, engine

settings = get_settings()


def initialize_database() -> None:
    """Create tables if needed and ensure reference seed data exists."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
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
        "TransitIQ – Smart Mobility & Journey Assistant API for Hyderabad, Telangana, and Andhra Pradesh. "
        "Supports Hyderabad Metro Rail, curated TSRTC/APSRTC buses, personal bike mileage & petrol calculations, "
        "travel budgets, expense tracking, and multi-language preferences."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
