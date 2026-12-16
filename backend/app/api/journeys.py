import json
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import JourneyHistory, User
from app.schemas.schemas import (
    JourneyHistoryOut,
    JourneySearchRequest,
    JourneySearchResponse,
    RouteOptionOut,
)
from app.services.petrol_service import resolve_city_petrol_price
from app.services.routing_service import (
    build_bike_option,
    find_bus_option,
    find_combined_bus_metro_option,
    find_metro_option,
    resolve_place_flexible,
)
from app.services.traffic_service import get_route_traffic_overlay

router = APIRouter(prefix="/api", tags=["Journey Planning & Traffic"])


@router.post("/journeys/search", response_model=JourneySearchResponse)
async def search_journeys(
    payload: JourneySearchRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """
    Compare Hyderabad Metro, curated TSRTC/APSRTC Bus, Combined Metro+Bus, and Personal Bike
    between any two locations (curated local hubs, global search results, GPS coords, or map clicks).
    """
    src_place = await resolve_place_flexible(
        db=db,
        name=payload.source,
        lat=payload.source_lat,
        lng=payload.source_lng,
        city=payload.source_city,
        state=payload.source_state,
    )
    dst_place = await resolve_place_flexible(
        db=db,
        name=payload.destination,
        lat=payload.dest_lat,
        lng=payload.dest_lng,
        city=payload.dest_city,
        state=payload.dest_state,
    )

    if not src_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not find starting location '{payload.source}'. Select a suggestion or pick on the map.",
        )
    if not dst_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not find destination '{payload.destination}'. Select a suggestion or pick on the map.",
        )
    if (
        abs(src_place.latitude - dst_place.latitude) < 0.0002
        and abs(src_place.longitude - dst_place.longitude) < 0.0002
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Starting location and destination are at the same point. Choose distinct locations.",
        )

    modes = set(payload.preferred_modes or ["metro", "bus", "bike", "combined"])
    options: List[RouteOptionOut] = []
    unavailable_notes: List[str] = []

    if "metro" in modes:
        metro_opt = find_metro_option(db, src_place, dst_place)
        if metro_opt:
            options.append(metro_opt)
        else:
            unavailable_notes.append(
                f"Hyderabad Metro Rail is unavailable between {src_place.name} and {dst_place.name} (outside Metro coverage or same station)."
            )

    if "bus" in modes:
        bus_opt = find_bus_option(db, src_place, dst_place)
        if bus_opt:
            options.append(bus_opt)
        else:
            unavailable_notes.append(
                f"No direct or 1-transfer curated RTC bus corridor found between {src_place.name} and {dst_place.name}."
            )

    if "combined" in modes:
        combined_opt = find_combined_bus_metro_option(db, src_place, dst_place)
        if combined_opt:
            options.append(combined_opt)

    petrol_info = await resolve_city_petrol_price(
        db=db,
        city=src_place.city or src_place.name,
        state=src_place.state,
        current_user=current_user,
    )

    if "bike" in modes:
        bike_name = payload.bike_model_name
        mileage = payload.mileage_kmpl
        petrol_price = payload.petrol_price_per_litre
        petrol_label = payload.petrol_source_label

        if current_user and current_user.preferences:
            if not bike_name:
                bike_name = current_user.preferences.preferred_bike_model or "Personal Bike"
            if payload.mileage_kmpl is None:
                mileage = current_user.preferences.default_mileage_kmpl

        bike_name = bike_name or "Personal Bike"
        if petrol_price is None:
            petrol_price = petrol_info["price_per_litre"]
            petrol_label = petrol_label or petrol_info["freshness_label"]
        else:
            petrol_label = petrol_label or "User-edited rate"

        bike_opt = await build_bike_option(
            source_place=src_place,
            dest_place=dst_place,
            bike_model_name=bike_name,
            mileage_kmpl=float(mileage or 40.0),
            petrol_price_per_litre=float(petrol_price),
            petrol_source_label=petrol_label,
            is_round_trip=payload.is_round_trip,
            rider_count=payload.rider_count,
        )
        options.append(bike_opt)

    saved_history_id: Optional[int] = None
    if current_user and payload.save_selected_mode:
        chosen = next((o for o in options if o.transport_type == payload.save_selected_mode), None)
        if chosen:
            bike_info = chosen.bike_details or {}
            entry = JourneyHistory(
                user_id=current_user.id,
                source=src_place.name,
                destination=dst_place.name,
                source_lat=src_place.latitude,
                source_lng=src_place.longitude,
                dest_lat=dst_place.latitude,
                dest_lng=dst_place.longitude,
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
                rider_count=int(bike_info.get("rider_count", payload.rider_count)),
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
        source=src_place,
        destination=dst_place,
        options=options,
        unavailable_notes=unavailable_notes,
        petrol_info=petrol_info,
        saved_history_id=saved_history_id,
    )


@router.get("/journeys/{journey_id}", response_model=JourneyHistoryOut)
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
        source_lat=journey.source_lat,
        source_lng=journey.source_lng,
        dest_lat=journey.dest_lat,
        dest_lng=journey.dest_lng,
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
        rider_count=journey.rider_count or 1,
        is_round_trip=journey.is_round_trip,
        instructions=json.loads(journey.instructions_json) if journey.instructions_json else [],
        route_geometry=json.loads(journey.route_geometry_json) if journey.route_geometry_json else [],
        journey_date=journey.journey_date,
        created_at=journey.created_at,
    )


@router.get("/traffic/route")
async def get_traffic_status(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float,
):
    """Fetch live road traffic overlay when a valid traffic API provider is configured, else honest unavailable status."""
    return await get_route_traffic_overlay(lat1=lat1, lon1=lng1, lat2=lat2, lon2=lng2)
