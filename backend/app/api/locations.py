from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.models import Location
from app.schemas.schemas import LocationOut
from app.services.geocoding_service import reverse_geocode_coords, search_global_places

router = APIRouter(prefix="/api", tags=["Locations & Geocoding"])


@router.get("/locations", response_model=List[LocationOut])
def list_locations(
    state: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List curated Telangana and Andhra Pradesh transit hubs."""
    query = db.query(Location)
    if state:
        query = query.filter(Location.state.ilike(f"%{state.strip()}%"))
    if city:
        query = query.filter(Location.city.ilike(f"%{city.strip()}%"))
    return query.order_by(Location.state.desc(), Location.city.asc(), Location.name.asc()).all()


@router.get("/locations/search", response_model=List[LocationOut])
def search_locations(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(default=15, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Search curated Telangana and Andhra Pradesh locations."""
    term = f"%{q.strip()}%"
    return (
        db.query(Location)
        .filter(
            or_(
                Location.name.ilike(term),
                Location.city.ilike(term),
                Location.state.ilike(term),
            )
        )
        .order_by(Location.is_metro_available.desc(), Location.name.asc())
        .limit(limit)
        .all()
    )


@router.get("/geocode/search")
async def geocode_search(
    q: str = Query(..., min_length=2, max_length=200),
    limit: int = Query(default=8, ge=1, le=15),
    db: Session = Depends(get_db),
):
    """Global place search via OpenStreetMap Nominatim/Photon enriched with local transit hubs."""
    return await search_global_places(db=db, query=q, limit=limit)


@router.get("/geocode/reverse")
async def geocode_reverse(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
):
    """Convert latitude/longitude coordinates to a readable address and city."""
    try:
        return await reverse_geocode_coords(lat=lat, lng=lng)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
