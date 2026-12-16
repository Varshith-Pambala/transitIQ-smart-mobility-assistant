import math
from typing import Any, Dict, List, Optional, Tuple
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


async def fetch_osrm_road_routes(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    alternatives: bool = True,
) -> Dict[str, Any]:
    """
    Query OSRM driving route for one or more road routes (distance, estimated duration, geometry).
    Never silently presents straight-line distance as road distance.
    """
    settings = get_settings()
    url = (
        f"{settings.OSRM_BASE_URL.rstrip('/')}/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}"
    )
    params = {
        "overview": "full",
        "geometries": "geojson",
        "alternatives": "true" if alternatives else "false",
    }
    try:
        async with httpx.AsyncClient(timeout=settings.OSRM_TIMEOUT_SECONDS) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        raw_routes = data.get("routes") or []
        if raw_routes:
            parsed: List[Dict[str, Any]] = []
            for idx, r in enumerate(raw_routes[:3]):
                dist_km = round(max(0.2, float(r["distance"]) / 1000.0), 2)
                dur_min = max(3, round(float(r["duration"]) / 60.0))
                coords = r.get("geometry", {}).get("coordinates", [])
                geometry = [[round(float(c[1]), 6), round(float(c[0]), 6)] for c in coords]
                parsed.append(
                    {
                        "route_index": idx,
                        "label": "Recommended Road Route" if idx == 0 else f"Alternative Road Route {idx}",
                        "distance_km": dist_km,
                        "duration_min": dur_min,
                        "geometry": geometry,
                    }
                )
            return {
                "routes": parsed,
                "distance_source": "osrm_road_routing",
                "warning": None,
            }
    except Exception:
        pass

    straight_km = haversine_km(lat1, lon1, lat2, lon2)
    est_road_km = round(max(0.5, straight_km * 1.25), 2)
    est_min = max(5, round((est_road_km / 28.0) * 60))
    warning = (
        f"Live OSRM road routing is temporarily unreachable; showing an approximate "
        f"fallback road estimate (~1.25x of {straight_km} km straight-line distance). "
        f"You can also enter exact road km manually."
    )
    return {
        "routes": [
            {
                "route_index": 0,
                "label": "Fallback Road Estimate",
                "distance_km": est_road_km,
                "duration_min": est_min,
                "geometry": [[lat1, lon1], [lat2, lon2]],
            }
        ],
        "distance_source": "fallback_estimated_road",
        "warning": warning,
    }


async def fetch_osrm_road_route(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> Tuple[Optional[float], Optional[int], List[List[float]], str, Optional[str]]:
    """Backwards-compatible single-route wrapper around fetch_osrm_road_routes."""
    res = await fetch_osrm_road_routes(lat1, lon1, lat2, lon2, alternatives=False)
    best = res["routes"][0]
    return best["distance_km"], best["duration_min"], best["geometry"], res["distance_source"], res["warning"]
