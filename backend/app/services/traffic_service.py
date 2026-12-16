from typing import Any, Dict, List, Optional
import httpx

from app.core.config import get_settings


def _group_congestion_segments(
    coords: List[List[float]],
    levels: List[str],
) -> List[Dict[str, Any]]:
    """Group consecutive polyline points sharing the same congestion level into colored segments."""
    if len(coords) < 2:
        return []
    color_map = {
        "low": "#16A34A",       # Green
        "moderate": "#EA580C",  # Orange
        "heavy": "#DC2626",     # Red
        "severe": "#DC2626",    # Red
        "unknown": "#64748B",   # Grey
        "unavailable": "#64748B",
    }
    segments: List[Dict[str, Any]] = []
    cur_level = levels[0] if levels else "unavailable"
    cur_coords = [coords[0], coords[1]]

    for idx in range(1, len(coords) - 1):
        lvl = levels[idx] if idx < len(levels) else "unavailable"
        norm_lvl = "heavy" if lvl == "severe" else (lvl if lvl in color_map else "unavailable")
        if norm_lvl == cur_level:
            cur_coords.append(coords[idx + 1])
        else:
            segments.append(
                {
                    "level": cur_level,
                    "color": color_map.get(cur_level, "#64748B"),
                    "coordinates": cur_coords,
                }
            )
            cur_level = norm_lvl
            cur_coords = [coords[idx], coords[idx + 1]]

    segments.append(
        {
            "level": cur_level,
            "color": color_map.get(cur_level, "#64748B"),
            "coordinates": cur_coords,
        }
    )
    return segments


async def get_route_traffic_overlay(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    fallback_geometry: Optional[List[List[float]]] = None,
) -> Dict[str, Any]:
    """
    Separate traffic-visualization service.
    Uses Mapbox driving-traffic API if MAPBOX_ACCESS_TOKEN is configured.
    Never fabricates live traffic when no traffic provider is configured; OSRM alone does not provide live traffic.
    """
    settings = get_settings()
    provider = settings.TRAFFIC_API_PROVIDER.strip().lower()

    if (provider == "mapbox" or (not provider and settings.MAPBOX_ACCESS_TOKEN)) and settings.MAPBOX_ACCESS_TOKEN:
        url = (
            f"https://api.mapbox.com/directions/v5/mapbox/driving-traffic/"
            f"{lon1},{lat1};{lon2},{lat2}"
        )
        params = {
            "geometries": "geojson",
            "overview": "full",
            "annotations": "congestion",
            "access_token": settings.MAPBOX_ACCESS_TOKEN,
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                data = resp.json()
            routes = data.get("routes") or []
            if routes:
                r = routes[0]
                raw_coords = r.get("geometry", {}).get("coordinates", [])
                coords = [[round(float(c[1]), 6), round(float(c[0]), 6)] for c in raw_coords]
                congestion = ((r.get("legs") or [{}])[0].get("annotation") or {}).get("congestion") or []
                segments = _group_congestion_segments(coords, congestion)
                return {
                    "traffic_available": True,
                    "provider": "mapbox_driving_traffic",
                    "is_live": True,
                    "explanation": "Live traffic congestion segments provided by Mapbox Driving-Traffic API.",
                    "segments": segments,
                }
        except Exception:
            pass

    # Honest unavailable response (Grey road overlay) when no valid traffic API key is configured
    coords = fallback_geometry if fallback_geometry and len(fallback_geometry) >= 2 else [[lat1, lon1], [lat2, lon2]]
    return {
        "traffic_available": False,
        "provider": "unavailable",
        "is_live": False,
        "explanation": (
            "Live traffic data is unavailable: OSRM road routing calculates road distance and geometry "
            "without live traffic conditions. Configure MAPBOX_ACCESS_TOKEN on the backend to enable live traffic overlays."
        ),
        "segments": [
            {
                "level": "unavailable",
                "color": "#64748B",
                "coordinates": coords,
            }
        ],
    }
