import math
from typing import List, Optional, Tuple
import httpx

from app.core.config import get_settings


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle (straight-line) distance in km between two coordinates."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


async def fetch_osrm_road_route(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> Tuple[Optional[float], Optional[int], List[List[float]], str, Optional[str]]:
    """
    Query OSRM driving route for road distance, estimated duration, and polyline geometry.

    Returns:
        (distance_km, duration_min, geometry_lat_lng, distance_source, warning_message)
    Never silently presents straight-line distance as road distance.
    """
    settings = get_settings()
    url = (
        f"{settings.OSRM_BASE_URL.rstrip('/')}/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
    )
    try:
        async with httpx.AsyncClient(timeout=settings.OSRM_TIMEOUT_SECONDS) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
        routes = data.get("routes") or []
        if routes:
            best = routes[0]
            dist_km = round(float(best["distance"]) / 1000.0, 2)
            # Adjust slightly for two-wheeler urban traffic vs generic OSRM car speed
            dur_min = max(5, round(float(best["duration"]) / 60.0))
            coords = best.get("geometry", {}).get("coordinates", [])
            geometry = [[round(float(c[1]), 6), round(float(c[0]), 6)] for c in coords]
            return dist_km, dur_min, geometry, "osrm_road_routing", None
    except Exception:
        pass

    # Explicit fallback: Haversine * 1.25 road factor, clearly labeled as fallback estimate
    straight_km = haversine_km(lat1, lon1, lat2, lon2)
    est_road_km = round(max(0.5, straight_km * 1.25), 2)
    est_min = max(5, round((est_road_km / 28.0) * 60))
    geometry = [[lat1, lon1], [lat2, lon2]]
    warning = (
        f"Live OSRM road routing is temporarily unreachable; showing an approximate "
        f"fallback road estimate (~1.25x of {straight_km} km straight-line distance). "
        f"You can also enter exact road km manually."
    )
    return est_road_km, est_min, geometry, "fallback_estimated_road", warning
