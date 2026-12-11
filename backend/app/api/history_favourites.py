import json
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import Favourite, JourneyHistory, User
from app.schemas.schemas import FavouriteCreate, FavouriteOut, JourneyHistoryOut

history_router = APIRouter(prefix="/api/history", tags=["Travel History"])
favourites_router = APIRouter(prefix="/api/favourites", tags=["Favourite Journeys"])


@history_router.get("", response_model=List[JourneyHistoryOut])
def list_history(
    transport_type: Optional[str] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List saved journey history for the authenticated user with optional date/mode filters."""
    query = db.query(JourneyHistory).filter(JourneyHistory.user_id == current_user.id)
    if transport_type:
        query = query.filter(JourneyHistory.transport_type == transport_type.strip().lower())
    if start_date:
        query = query.filter(JourneyHistory.journey_date >= start_date)
    if end_date:
        query = query.filter(JourneyHistory.journey_date <= end_date)

    rows = query.order_by(JourneyHistory.journey_date.desc(), JourneyHistory.id.desc()).all()
    return [
        JourneyHistoryOut(
            id=r.id,
            source=r.source,
            destination=r.destination,
            transport_type=r.transport_type,
            distance_km=r.distance_km,
            distance_source=r.distance_source,
            estimated_duration_min=r.estimated_duration_min,
            estimated_cost_inr=r.estimated_cost_inr,
            transfers=r.transfers,
            bike_model_name=r.bike_model_name,
            mileage_used_kmpl=r.mileage_used_kmpl,
            petrol_price_used=r.petrol_price_used,
            fuel_required_litres=r.fuel_required_litres,
            petrol_source_label=r.petrol_source_label,
            is_round_trip=r.is_round_trip,
            instructions=json.loads(r.instructions_json) if r.instructions_json else [],
            route_geometry=json.loads(r.route_geometry_json) if r.route_geometry_json else [],
            journey_date=r.journey_date,
            created_at=r.created_at,
        )
        for r in rows
    ]


@history_router.delete("/{journey_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_history_item(
    journey_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a journey history entry owned by the authenticated user."""
    item = (
        db.query(JourneyHistory)
        .filter(JourneyHistory.id == journey_id, JourneyHistory.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Journey history record not found.")
    db.delete(item)
    db.commit()
    return None


@favourites_router.get("", response_model=List[FavouriteOut])
def list_favourites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List saved favourite journeys for the authenticated user."""
    return (
        db.query(Favourite)
        .filter(Favourite.user_id == current_user.id)
        .order_by(Favourite.created_at.desc(), Favourite.id.desc())
        .all()
    )


@favourites_router.post("", response_model=FavouriteOut, status_code=status.HTTP_201_CREATED)
def create_favourite(
    payload: FavouriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Save a favourite journey route for quick future access."""
    fav = Favourite(
        user_id=current_user.id,
        label=payload.label.strip() if payload.label else f"{payload.source.strip()} to {payload.destination.strip()}",
        source=payload.source.strip(),
        destination=payload.destination.strip(),
        preferred_transport=payload.preferred_transport,
    )
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav


@favourites_router.delete("/{favourite_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_favourite(
    favourite_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a saved favourite journey owned by the authenticated user."""
    fav = (
        db.query(Favourite)
        .filter(Favourite.id == favourite_id, Favourite.user_id == current_user.id)
        .first()
    )
    if not fav:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Favourite journey not found.")
    db.delete(fav)
    db.commit()
    return None
