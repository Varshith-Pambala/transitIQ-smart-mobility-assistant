import json
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import JourneyHistory, PetrolPrice, User
from app.schemas.schemas import (
    JourneyHistoryOut,
    JourneySearchRequest,
    JourneySearchResponse,
    LocationOut,
    RouteOptionOut,
)
from app.services.routing_service import (
    build_bike_option,
    find_bus_option,
    find_combined_bus_metro_option,
    find_metro_option,
    resolve_location,
)

router = APIRouter(prefix="/api/journeys", tags=["Journey Planning"])


@router.post("/search", response_model=JourneySearchResponse)
async def search_journeys(
    payload: JourneySearchRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Compare Metro, Bus, Bike, and Combined Metro+Bus options between two locations."""
    src_loc = resolve_location(db, payload.source)
    dst_loc = resolve_location(db, payload.destination)

    if not src_loc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Source location '{payload.source}' was not found in our Telangana/AP locations dataset.",
        )
    if not dst_loc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Destination location '{payload.destination}' was not found in our Telangana/AP locations dataset.",
        )
    if src_loc.id == dst_loc.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and destination resolve to the same location.",
        )

    modes = set(payload.preferred_modes or ["metro", "bus", "bike", "combined"])
    options: List[RouteOptionOut] = []
    unavailable_notes: List[str] = []

    if "metro" in modes:
        metro_opt = find_metro_option(db, src_loc, dst_loc)
        if metro_opt:
            options.append(metro_opt)
        else:
            unavailable_notes.append(
                f"Direct Hyderabad Metro Rail connection is unavailable between {src_loc.name} and {dst_loc.name}."
            )

    if "bus" in modes:
        bus_opt = find_bus_option(db, src_loc, dst_loc)
        if bus_opt:
            options.append(bus_opt)
        else:
            unavailable_notes.append(
                f"No direct or 1-transfer curated RTC bus corridor found between {src_loc.name} and {dst_loc.name}."
            )

    if "combined" in modes:
        combined_opt = find_combined_bus_metro_option(db, src_loc, dst_loc)
        if combined_opt:
            options.append(combined_opt)

    if "bike" in modes:
        bike_name = payload.bike_model_name
        mileage = payload.mileage_kmpl
        petrol_price = payload.petrol_price_per_litre
        petrol_label = payload.petrol_source_label or "Reference estimate (editable)"

        if current_user and current_user.preferences:
            if not bike_name:
                bike_name = current_user.preferences.preferred_bike_model or "Personal Bike"
            if payload.mileage_kmpl is None:
                mileage = current_user.preferences.default_mileage_kmpl
            if payload.petrol_price_per_litre is None:
                petrol_price = current_user.preferences.preferred_petrol_price
        else:
            bike_name = bike_name or "Personal Bike"
            if petrol_price is None:
                latest = (
                    db.query(PetrolPrice)
                    .filter(PetrolPrice.location_name.ilike(f"%{src_loc.city}%"))
                    .order_by(PetrolPrice.price_date.desc(), PetrolPrice.id.desc())
                    .first()
                )
                petrol_price = latest.price_per_litre if latest else 107.41

        bike_opt = await build_bike_option(
            source_loc=src_loc,
            dest_loc=dst_loc,
            bike_model_name=bike_name,
            mileage_kmpl=float(mileage or 40.0),
            petrol_price_per_litre=float(petrol_price or 107.41),
            petrol_source_label=petrol_label,
            is_round_trip=payload.is_round_trip,
        )
        options.append(bike_opt)

    saved_history_id: Optional[int] = None
    if current_user and payload.save_selected_mode:
        chosen = next((o for o in options if o.transport_type == payload.save_selected_mode), None)
        if chosen:
            bike_info = chosen.bike_details or {}
            entry = JourneyHistory(
                user_id=current_user.id,
                source=src_loc.name,
                destination=dst_loc.name,
                transport_type=chosen.transport_type,
                distance_km=chosen.distance_km,
                distance_source=chosen.distance_source,
                estimated_duration_min=chosen.estimated_duration_min,
                estimated_cost_inr=chosen.estimated_cost_inr,
                transfers=chosen.transfers,
                bike_model_name=bike_info.get("bike_model_name"),
                mileage_used_kmpl=bike_info.get("mileage_kmpl"),
                petrol_price_used=bike_info.get("petrol_price_per_litre"),
                fuel_required_litres=bike_info.get("active_fuel_litres"),
                petrol_source_label=bike_info.get("petrol_source_label"),
                is_round_trip=bool(bike_info.get("is_round_trip", False)),
                instructions_json=json.dumps(chosen.instructions),
                route_geometry_json=json.dumps(chosen.route_geometry),
                journey_date=date.today(),
            )
            db.add(entry)
            db.commit()
            db.refresh(entry)
            saved_history_id = entry.id

    return JourneySearchResponse(
        source=LocationOut.model_validate(src_loc),
        destination=LocationOut.model_validate(dst_loc),
        options=options,
        unavailable_notes=unavailable_notes,
        saved_history_id=saved_history_id,
    )


@router.get("/{journey_id}", response_model=JourneyHistoryOut)
def get_journey_detail(
    journey_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve a specific saved journey belonging to the authenticated user."""
    journey = (
        db.query(JourneyHistory)
        .filter(JourneyHistory.id == journey_id, JourneyHistory.user_id == current_user.id)
        .first()
    )
    if not journey:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journey record not found.",
        )

    return JourneyHistoryOut(
        id=journey.id,
        source=journey.source,
        destination=journey.destination,
        transport_type=journey.transport_type,
        distance_km=journey.distance_km,
        distance_source=journey.distance_source,
        estimated_duration_min=journey.estimated_duration_min,
        estimated_cost_inr=journey.estimated_cost_inr,
        transfers=journey.transfers,
        bike_model_name=journey.bike_model_name,
        mileage_used_kmpl=journey.mileage_used_kmpl,
        petrol_price_used=journey.petrol_price_used,
        fuel_required_litres=journey.fuel_required_litres,
        petrol_source_label=journey.petrol_source_label,
        is_round_trip=journey.is_round_trip,
        instructions=json.loads(journey.instructions_json) if journey.instructions_json else [],
        route_geometry=json.loads(journey.route_geometry_json) if journey.route_geometry_json else [],
        journey_date=journey.journey_date,
        created_at=journey.created_at,
    )
