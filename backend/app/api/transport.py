import json
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.database.session import get_db
from app.models.models import BikeModel, BusStop, MetroStation, TransportRoute, User
from app.schemas.schemas import BikeModelOut, BusStopOut, MetroStationOut

router = APIRouter(prefix="/api/transport", tags=["Transport Data"])


@router.get("/metro")
def get_metro_network(db: Session = Depends(get_db)):
    """Return curated Hyderabad Metro stations grouped across lines."""
    stations = (
        db.query(MetroStation)
        .order_by(MetroStation.line_name.asc(), MetroStation.sequence_order.asc())
        .all()
    )
    lines = {}
    for st in stations:
        lines.setdefault(st.line_name, []).append(MetroStationOut.model_validate(st))
    return {
        "note": "Curated Hyderabad Metro Rail reference dataset (estimates only; no live train schedule).",
        "total_stations": len(stations),
        "lines": lines,
        "stations": [MetroStationOut.model_validate(s) for s in stations],
    }


@router.get("/bus")
def get_bus_network(db: Session = Depends(get_db)):
    """Return curated TSRTC/APSRTC bus stops and corridor routes."""
    stops = db.query(BusStop).order_by(BusStop.city.asc(), BusStop.name.asc()).all()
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
        "note": "Curated TSRTC & APSRTC route estimates (not live GPS bus tracking).",
        "stops": [BusStopOut.model_validate(s) for s in stops],
        "routes": formatted_routes,
    }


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
