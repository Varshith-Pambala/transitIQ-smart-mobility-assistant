import json
from datetime import date
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import BikeModel, JourneyHistory, PetrolPrice, User
from app.schemas.schemas import (
    BikeCalculateRequest,
    BikeCalculateResponse,
    BikeModelCreate,
    BikeModelOut,
    PetrolPriceCreate,
    PetrolPriceOut,
)
from app.services.bike_service import calculate_bike_metrics
from app.services.petrol_service import resolve_city_petrol_price
from app.services.routing_service import resolve_place_flexible
from app.services.traffic_service import get_route_traffic_overlay
from app.utils.geo import fetch_osrm_road_routes

bike_router = APIRouter(prefix="/api/bike", tags=["Bike Planner"])
petrol_router = APIRouter(prefix="/api/petrol", tags=["Petrol Prices"])


@bike_router.get("/models", response_model=List[BikeModelOut])
def list_bike_models(
    q: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """List searchable commuter bikes plus custom bikes saved by the user."""
    query = db.query(BikeModel)
    if current_user:
        query = query.filter(
            or_(BikeModel.is_custom.is_(False), BikeModel.created_by_user_id == current_user.id)
        )
    else:
        query = query.filter(BikeModel.is_custom.is_(False))

    if q:
        term = f"%{q.strip()}%"
        query = query.filter(or_(BikeModel.model_name.ilike(term), BikeModel.brand.ilike(term)))
    return query.order_by(BikeModel.is_custom.asc(), BikeModel.brand.asc(), BikeModel.model_name.asc()).all()


@bike_router.post("/models", response_model=BikeModelOut, status_code=status.HTTP_201_CREATED)
def create_custom_bike_model(
    payload: BikeModelCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Save a custom bike model with user-defined mileage and fuel type."""
    bike = BikeModel(
        brand=payload.brand.strip(),
        model_name=payload.model_name.strip(),
        engine_cc=payload.engine_cc,
        fuel_type=payload.fuel_type.strip() or "Petrol",
        max_riders=payload.max_riders,
        approx_mileage_kmpl=round(payload.approx_mileage_kmpl, 2),
        mileage_note="User-entered custom bike mileage",
        is_custom=True,
        created_by_user_id=current_user.id,
    )
    db.add(bike)
    db.commit()
    db.refresh(bike)
    return bike


@bike_router.post("/calculate", response_model=BikeCalculateResponse)
async def calculate_bike_journey(
    payload: BikeCalculateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """
    Calculate one-way and round-trip fuel consumption & petrol expense.
    Supports global coordinates (search/GPS/map click), named places, or manual distance_km,
    plus OSRM alternative route comparisons and optional traffic overlay.
    """
    distance_km = payload.distance_km
    distance_source = "manual_input"
    distance_warning: Optional[str] = None
    geometry: List[List[float]] = []
    alternative_routes: List[Dict[str, Any]] = []
    traffic: Optional[Dict[str, Any]] = None
    est_duration_min = 0

    src_name = payload.source
    dst_name = payload.destination
    src_lat = payload.source_lat
    src_lng = payload.source_lng
    dst_lat = payload.dest_lat
    dst_lng = payload.dest_lng

    if not payload.distance_km and ((payload.source and payload.destination) or (src_lat is not None and dst_lat is not None)):
        src_place = await resolve_place_flexible(
            db=db,
            name=payload.source or "Starting Location",
            lat=src_lat,
            lng=src_lng,
        )
        dst_place = await resolve_place_flexible(
            db=db,
            name=payload.destination or "Destination",
            lat=dst_lat,
            lng=dst_lng,
        )
        if not src_place or not dst_place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or both locations could not be geocoded. Select from suggestions, pick on map, or provide manual distance in km.",
            )
        if (
            abs(src_place.latitude - dst_place.latitude) < 0.0002
            and abs(src_place.longitude - dst_place.longitude) < 0.0002
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Starting location and destination must be different points.",
            )

        src_name = src_place.name
        dst_name = dst_place.name
        src_lat = src_place.latitude
        src_lng = src_place.longitude
        dst_lat = dst_place.latitude
        dst_lng = dst_place.longitude

        osrm_data = await fetch_osrm_road_routes(
            src_place.latitude,
            src_place.longitude,
            dst_place.latitude,
            dst_place.longitude,
            alternatives=True,
        )
        routes = osrm_data["routes"]
        primary = routes[0]
        distance_km = primary["distance_km"]
        est_duration_min = primary["duration_min"]
        geometry = primary["geometry"]
        distance_source = osrm_data["distance_source"]
        distance_warning = osrm_data["warning"]

        for r in routes:
            m = calculate_bike_metrics(
                distance_km=r["distance_km"],
                mileage_kmpl=payload.mileage_kmpl,
                petrol_price_per_litre=payload.petrol_price_per_litre,
                is_round_trip=payload.is_round_trip,
            )
            alternative_routes.append(
                {
                    "route_index": r["route_index"],
                    "label": r["label"],
                    "distance_km": float(m["active_distance_km"]),
                    "duration_min": r["duration_min"] * (2 if payload.is_round_trip else 1),
                    "fuel_litres": float(m["active_fuel_litres"]),
                    "cost_inr": float(m["active_cost_inr"]),
                    "geometry": r["geometry"],
                }
            )

        traffic = await get_route_traffic_overlay(
            src_place.latitude,
            src_place.longitude,
            dst_place.latitude,
            dst_place.longitude,
            fallback_geometry=geometry,
        )
    elif distance_km is not None:
        est_duration_min = max(5, round((distance_km / 30.0) * 60))
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either starting & destination locations or a manual distance_km value.",
        )

    metrics = calculate_bike_metrics(
        distance_km=float(distance_km),
        mileage_kmpl=payload.mileage_kmpl,
        petrol_price_per_litre=payload.petrol_price_per_litre,
        is_round_trip=payload.is_round_trip,
    )
    active_dur = est_duration_min * (2 if payload.is_round_trip else 1)

    saved_history_id: Optional[int] = None
    if payload.save_to_history:
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Please log in to save bike calculations to your journey history.",
            )
        instructions = [
            f"Bike: {payload.bike_model_name} ({payload.fuel_type}, {payload.rider_count} {'rider' if payload.rider_count == 1 else 'riders'}, mileage: {payload.mileage_kmpl} km/L).",
            f"Petrol rate used: ₹{payload.petrol_price_per_litre:.2f}/L ({payload.petrol_location} — {payload.petrol_source_label}).",
            f"Fuel required: {metrics['active_fuel_litres']} L | Estimated petrol cost: ₹{metrics['active_cost_inr']:.2f}.",
        ]
        entry = JourneyHistory(
            user_id=current_user.id,
            source=src_name or "Manual Distance",
            destination=dst_name or f"{metrics['one_way_distance_km']} km ride",
            source_lat=src_lat,
            source_lng=src_lng,
            dest_lat=dst_lat,
            dest_lng=dst_lng,
            transport_type="bike",
            distance_km=float(metrics["active_distance_km"]),
            distance_source=distance_source,
            estimated_duration_min=active_dur,
            estimated_cost_inr=float(metrics["active_cost_inr"]),
            transfers=0,
            bike_model_name=payload.bike_model_name,
            mileage_used_kmpl=payload.mileage_kmpl,
            petrol_price_used=payload.petrol_price_per_litre,
            fuel_required_litres=float(metrics["active_fuel_litres"]),
            petrol_source_label=payload.petrol_source_label,
            rider_count=payload.rider_count,
            is_round_trip=payload.is_round_trip,
            instructions_json=json.dumps(instructions),
            route_geometry_json=json.dumps(geometry),
            journey_date=date.today(),
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        saved_history_id = entry.id

    return BikeCalculateResponse(
        source=src_name,
        destination=dst_name,
        source_lat=src_lat,
        source_lng=src_lng,
        dest_lat=dst_lat,
        dest_lng=dst_lng,
        bike_model_name=payload.bike_model_name,
        fuel_type=payload.fuel_type,
        rider_count=payload.rider_count,
        mileage_kmpl=payload.mileage_kmpl,
        petrol_price_per_litre=payload.petrol_price_per_litre,
        petrol_location=payload.petrol_location,
        petrol_source_label=payload.petrol_source_label,
        one_way_distance_km=float(metrics["one_way_distance_km"]),
        round_trip_distance_km=float(metrics["round_trip_distance_km"]),
        active_distance_km=float(metrics["active_distance_km"]),
        is_round_trip=payload.is_round_trip,
        one_way_fuel_litres=float(metrics["one_way_fuel_litres"]),
        round_trip_fuel_litres=float(metrics["round_trip_fuel_litres"]),
        active_fuel_litres=float(metrics["active_fuel_litres"]),
        one_way_cost_inr=float(metrics["one_way_cost_inr"]),
        round_trip_cost_inr=float(metrics["round_trip_cost_inr"]),
        active_cost_inr=float(metrics["active_cost_inr"]),
        estimated_duration_min=active_dur,
        distance_source=distance_source,
        distance_warning=distance_warning,
        route_geometry=geometry,
        alternative_routes=alternative_routes,
        traffic=traffic,
        saved_history_id=saved_history_id,
    )


@petrol_router.get("/prices", response_model=List[PetrolPriceOut])
def list_petrol_prices(
    state: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """List latest stored petrol prices (seed reference estimates + user-entered manual rates)."""
    query = db.query(PetrolPrice)
    if current_user:
        query = query.filter(
            or_(PetrolPrice.entered_by_user_id.is_(None), PetrolPrice.entered_by_user_id == current_user.id)
        )
    else:
        query = query.filter(PetrolPrice.entered_by_user_id.is_(None))

    if state:
        query = query.filter(PetrolPrice.state.ilike(f"%{state.strip()}%"))
    if location:
        query = query.filter(PetrolPrice.location_name.ilike(f"%{location.strip()}%"))

    return query.order_by(PetrolPrice.price_date.desc(), PetrolPrice.id.desc()).all()


@petrol_router.get("/by-city")
async def get_petrol_price_by_city(
    city: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Resolve petrol price for a detected city/state with clear freshness and source metadata."""
    return await resolve_city_petrol_price(db=db, city=city, state=state, current_user=current_user)


@petrol_router.post("/prices", response_model=PetrolPriceOut, status_code=status.HTTP_201_CREATED)
def add_manual_petrol_price(
    payload: PetrolPriceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Store a user-provided manual petrol price for any city."""
    entry = PetrolPrice(
        location_name=payload.location_name.strip(),
        state=payload.state.strip(),
        price_per_litre=round(payload.price_per_litre, 2),
        price_date=payload.price_date or date.today(),
        source_type="manual",
        source_note=payload.source_note or "Manually entered by user",
        entered_by_user_id=current_user.id,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
