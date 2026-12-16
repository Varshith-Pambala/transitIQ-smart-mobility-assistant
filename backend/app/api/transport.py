import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.database.session import get_db
from app.models.models import BikeModel, BusStop, MetroStation, TransportRoute, User
from app.schemas.schemas import BikeModelOut, BusStopOut, MetroStationOut, ResolvedPlaceOut
from app.services.routing_service import find_bus_option, plan_metro_between_stations

router = APIRouter(prefix="/api/transport", tags=["Transport Data"])


@router.get("/metro")
def get_metro_network(
    q: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Return verified curated Hyderabad Metro stations grouped across Red, Blue, and Green lines."""
    query = db.query(MetroStation)
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                MetroStation.name.ilike(term),
                MetroStation.code.ilike(term),
                MetroStation.line_name.ilike(term),
            )
        )
    stations = query.order_by(MetroStation.line_name.asc(), MetroStation.sequence_order.asc()).all()
    lines = {}
    for st in stations:
        lines.setdefault(st.line_name, []).append(MetroStationOut.model_validate(st))
    return {
        "note": "Curated Hyderabad Metro Rail station dataset (estimates only; live train arrival tracking is unavailable).",
        "operating_reference": {
            "first_train": "~06:00 AM (General reference; verify official HMRL schedule)",
            "last_train": "~11:00 PM (General reference; verify official HMRL schedule)",
            "operating_days": "Daily (Mon–Sun; public holiday timings may vary)",
            "fare_note": "Station-count slab estimate (₹10–₹60); check HMRL counter/app for exact fare.",
        },
        "total_stations": len(stations),
        "lines": lines,
        "stations": [MetroStationOut.model_validate(s) for s in stations],
    }


@router.get("/metro/plan")
def plan_metro_route(
    from_station: str = Query(..., min_length=1),
    to_station: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    """Find a station-to-station Hyderabad Metro route with interchanges, stops, and estimated fare."""
    stations = (
        db.query(MetroStation)
        .order_by(MetroStation.line_name.asc(), MetroStation.sequence_order.asc())
        .all()
    )
    f_q = from_station.strip().lower()
    t_q = to_station.strip().lower()
    start_nodes = [s for s in stations if s.name.lower() == f_q or f_q in s.name.lower()]
    end_nodes = [s for s in stations if s.name.lower() == t_q or t_q in s.name.lower()]

    if not start_nodes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Starting Metro station '{from_station}' not found.",
        )
    if not end_nodes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Destination Metro station '{to_station}' not found.",
        )

    plan = plan_metro_between_stations(
        db=db,
        start_nodes=start_nodes,
        end_ids={s.id for s in end_nodes},
        stations=stations,
    )
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Starting and destination Metro stations cannot be the same station.",
        )
    return plan


@router.get("/bus")
def get_bus_network(
    q: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Return curated TSRTC/APSRTC bus stops and corridor routes."""
    stop_query = db.query(BusStop)
    if q:
        term = f"%{q.strip()}%"
        stop_query = stop_query.filter(
            or_(BusStop.name.ilike(term), BusStop.area.ilike(term), BusStop.city.ilike(term))
        )
    stops = stop_query.order_by(BusStop.city.asc(), BusStop.name.asc()).all()
    routes = db.query(TransportRoute).filter(TransportRoute.transport_type == "bus").all()
    formatted_routes = [
        {
            "id": r.id,
            "route_code": r.route_code,
            "route_name": r.route_name,
            "origin_name": r.origin_name,
            "destination_name": r.destination_name,
            "distance_km": r.distance_km,
            "estimated_duration_min": r.estimated_duration_min,
            "estimated_fare_inr": r.estimated_fare_inr,
            "frequency_note": r.frequency_note,
            "stops": json.loads(r.stops_json),
            "is_curated_estimate": r.is_curated_estimate,
        }
        for r in routes
    ]
    return {
        "note": "Curated TSRTC & APSRTC route estimates (live TSRTC GPS bus tracking is unavailable).",
        "stops": [BusStopOut.model_validate(s) for s in stops],
        "routes": formatted_routes,
    }


@router.get("/bus/plan")
def plan_bus_route(
    from_stop: str = Query(..., min_length=1),
    to_stop: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    """Find a direct or 1-transfer curated TSRTC/APSRTC bus route between two stops."""
    stops = db.query(BusStop).all()
    f_q = from_stop.strip().lower()
    t_q = to_stop.strip().lower()

    src_stop = next((s for s in stops if s.area.lower() == f_q or s.name.lower() == f_q or f_q in s.name.lower() or f_q in s.area.lower()), None)
    dst_stop = next((s for s in stops if s.area.lower() == t_q or s.name.lower() == t_q or t_q in s.name.lower() or t_q in s.area.lower()), None)

    if not src_stop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Starting bus stop '{from_stop}' not found in curated TSRTC/APSRTC stops.",
        )
    if not dst_stop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Destination bus stop '{to_stop}' not found in curated TSRTC/APSRTC stops.",
        )

    src_place = ResolvedPlaceOut(
        name=src_stop.area,
        city=src_stop.city,
        state=src_stop.state,
        latitude=src_stop.latitude,
        longitude=src_stop.longitude,
        is_bus_available=True,
    )
    dst_place = ResolvedPlaceOut(
        name=dst_stop.area,
        city=dst_stop.city,
        state=dst_stop.state,
        latitude=dst_stop.latitude,
        longitude=dst_stop.longitude,
        is_bus_available=True,
    )
    plan = find_bus_option(db, src_place, dst_place)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No direct or 1-transfer curated bus route found between {src_stop.area} and {dst_stop.area}.",
        )
    return plan


@router.get("/bikes", response_model=list[BikeModelOut])
def get_bikes(
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Return seeded bike models plus any custom bikes added by the signed-in user."""
    query = db.query(BikeModel)
    if current_user:
        query = query.filter(
            or_(BikeModel.is_custom.is_(False), BikeModel.created_by_user_id == current_user.id)
        )
    else:
        query = query.filter(BikeModel.is_custom.is_(False))
    return query.order_by(BikeModel.is_custom.asc(), BikeModel.brand.asc(), BikeModel.model_name.asc()).all()
