from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.models import Location
from app.schemas.schemas import LocationOut

router = APIRouter(prefix="/api/locations", tags=["Locations"])


@router.get("", response_model=List[LocationOut])
def list_locations(
    state: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List supported Telangana and Andhra Pradesh locations."""
    query = db.query(Location)
    if state:
        query = query.filter(Location.state.ilike(f"%{state.strip()}%"))
    if city:
        query = query.filter(Location.city.ilike(f"%{city.strip()}%"))
    return query.order_by(Location.state.desc(), Location.city.asc(), Location.name.asc()).all()


@router.get("/search", response_model=List[LocationOut])
def search_locations(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(default=15, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Search locations across Hyderabad, Telangana, and Andhra Pradesh."""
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
