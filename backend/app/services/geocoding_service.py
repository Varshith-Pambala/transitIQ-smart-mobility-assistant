import asyncio
import time
from typing import Any, Dict, List, Optional, Tuple
import httpx
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import Location

# In-memory TTL cache to respect Nominatim rate limits (1 req/sec policy)
_SEARCH_CACHE: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}
_REVERSE_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_CACHE_TTL_SECONDS = 300.0
_NOMINATIM_LOCK = asyncio.Lock()
_LAST_NOMINATIM_CALL = 0.0


def _format_local_location(loc: Location) -> Dict[str, Any]:
    return {
        "id": f"local-{loc.id}",
        "name": loc.name,
        "display_name": f"{loc.name}, {loc.city}, {loc.state}, India",
        "city": loc.city,
        "state": loc.state,
        "country": "India",
        "latitude": loc.latitude,
        "longitude": loc.longitude,
        "category": loc.area_type,
        "is_metro_available": loc.is_metro_available,
        "is_bus_available": loc.is_bus_available,
        "source": "local_transit_hub",
    }


def _extract_city_state_country(address: Dict[str, Any]) -> Tuple[str, str, str]:
    city = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or address.get("suburb")
        or address.get("county")
        or address.get("state_district")
        or ""
    )
    state = address.get("state") or address.get("region") or ""
    country = address.get("country") or ""
    return city, state, country


async def _respect_nominatim_rate_limit() -> None:
    global _LAST_NOMINATIM_CALL
    async with _NOMINATIM_LOCK:
        elapsed = time.monotonic() - _LAST_NOMINATIM_CALL
        if elapsed < 1.05:
            await asyncio.sleep(1.05 - elapsed)
        _LAST_NOMINATIM_CALL = time.monotonic()


async def _query_nominatim_search(query: str, limit: int) -> List[Dict[str, Any]]:
    settings = get_settings()
    await _respect_nominatim_rate_limit()
    url = f"{settings.NOMINATIM_BASE_URL.rstrip('/')}/search"
    params = {
        "q": query,
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": limit,
    }
    headers = {"User-Agent": settings.GEOCODER_USER_AGENT}
    async with httpx.AsyncClient(timeout=settings.GEOCODER_TIMEOUT_SECONDS) as client:
        resp = await client.get(url, params=params, headers=headers)
        resp.raise_for_status()
        items = resp.json()

    results: List[Dict[str, Any]] = []
    for item in items:
        addr = item.get("address") or {}
        city, state, country = _extract_city_state_country(addr)
        short_name = (
            item.get("name")
            or addr.get("road")
            or addr.get("suburb")
            or city
            or (item.get("display_name") or "").split(",")[0]
        ).strip()
        results.append(
            {
                "id": f"osm-{item.get('place_id')}",
                "name": short_name,
                "display_name": item.get("display_name") or short_name,
                "city": city or short_name,
                "state": state,
                "country": country,
                "latitude": float(item["lat"]),
                "longitude": float(item["lon"]),
                "category": item.get("type") or item.get("class") or "place",
                "is_metro_available": False,
                "is_bus_available": False,
                "source": "nominatim",
            }
        )
    return results


async def _query_photon_search(query: str, limit: int) -> List[Dict[str, Any]]:
    settings = get_settings()
    url = f"{settings.PHOTON_BASE_URL.rstrip('/')}/api/"
    params = {"q": query, "limit": limit}
    headers = {"User-Agent": settings.GEOCODER_USER_AGENT}
    async with httpx.AsyncClient(timeout=settings.GEOCODER_TIMEOUT_SECONDS) as client:
        resp = await client.get(url, params=params, headers=headers)
        resp.raise_for_status()
        data = resp.json()

    results: List[Dict[str, Any]] = []
    for idx, feat in enumerate(data.get("features") or []):
        props = feat.get("properties") or {}
        coords = (feat.get("geometry") or {}).get("coordinates") or []
        if len(coords) < 2:
            continue
        name = props.get("name") or props.get("street") or props.get("city") or "Selected Place"
        city = props.get("city") or props.get("county") or props.get("district") or ""
        state = props.get("state") or ""
        country = props.get("country") or ""
        parts = [p for p in [name, city, state, country] if p]
        results.append(
            {
                "id": f"photon-{props.get('osm_id', idx)}",
                "name": name,
                "display_name": ", ".join(dict.fromkeys(parts)),
                "city": city or name,
                "state": state,
                "country": country,
                "latitude": float(coords[1]),
                "longitude": float(coords[0]),
                "category": props.get("osm_value") or "place",
                "is_metro_available": False,
                "is_bus_available": False,
                "source": "photon",
            }
        )
    return results


async def search_global_places(db: Session, query: str, limit: int = 8) -> Dict[str, Any]:
    """
    Search worldwide places via OpenStreetMap Nominatim (with Photon fallback),
    enriched with matching local Hyderabad/Telangana/AP transit hubs.
    """
    clean_q = query.strip()
    term = f"%{clean_q}%"
    local_matches = (
        db.query(Location)
        .filter(
            or_(
                Location.name.ilike(term),
                Location.city.ilike(term),
                Location.state.ilike(term),
            )
        )
        .order_by(Location.is_metro_available.desc(), Location.name.asc())
        .limit(4)
        .all()
    )
    local_items = [_format_local_location(loc) for loc in local_matches]

    cache_key = f"{clean_q.lower()}:{limit}"
    now = time.monotonic()
    remote_items: List[Dict[str, Any]] = []
    provider_used = "local_only"
    warning: Optional[str] = None

    cached = _SEARCH_CACHE.get(cache_key)
    if cached and (now - cached[0]) < _CACHE_TTL_SECONDS:
        remote_items = cached[1]
        provider_used = "cache"
    else:
        try:
            remote_items = await _query_nominatim_search(clean_q, limit=limit)
            provider_used = "nominatim"
            _SEARCH_CACHE[cache_key] = (now, remote_items)
        except Exception:
            try:
                remote_items = await _query_photon_search(clean_q, limit=limit)
                provider_used = "photon"
                _SEARCH_CACHE[cache_key] = (now, remote_items)
            except Exception:
                warning = (
                    "Global geocoding service is temporarily unreachable; showing matching curated local hubs only."
                )

    # Deduplicate near-identical coordinates/names while prioritizing local transit hubs first
    combined: List[Dict[str, Any]] = list(local_items)
    for item in remote_items:
        is_dup = any(
            abs(existing["latitude"] - item["latitude"]) < 0.004
            and abs(existing["longitude"] - item["longitude"]) < 0.004
            for existing in combined
        )
        if not is_dup:
            combined.append(item)

    return {
        "query": clean_q,
        "provider": provider_used,
        "attribution": "Search data © OpenStreetMap contributors (Nominatim / Photon)",
        "warning": warning,
        "results": combined[:limit],
    }


async def reverse_geocode_coords(lat: float, lng: float) -> Dict[str, Any]:
    """Convert latitude/longitude coordinates into a readable address and city/state."""
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0):
        raise ValueError("Coordinates out of valid geographic bounds.")

    cache_key = f"{round(lat, 5)}:{round(lng, 5)}"
    now = time.monotonic()
    cached = _REVERSE_CACHE.get(cache_key)
    if cached and (now - cached[0]) < _CACHE_TTL_SECONDS:
        return cached[1]

    settings = get_settings()
    try:
        await _respect_nominatim_rate_limit()
        url = f"{settings.NOMINATIM_BASE_URL.rstrip('/')}/reverse"
        params = {"lat": lat, "lon": lng, "format": "jsonv2", "addressdetails": 1}
        headers = {"User-Agent": settings.GEOCODER_USER_AGENT}
        async with httpx.AsyncClient(timeout=settings.GEOCODER_TIMEOUT_SECONDS) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        addr = data.get("address") or {}
        city, state, country = _extract_city_state_country(addr)
        short_name = (
            data.get("name")
            or addr.get("road")
            or addr.get("neighbourhood")
            or addr.get("suburb")
            or city
            or f"{lat:.4f}, {lng:.4f}"
        )
        result = {
            "name": short_name,
            "display_name": data.get("display_name") or short_name,
            "city": city or short_name,
            "state": state,
            "country": country,
            "latitude": round(lat, 6),
            "longitude": round(lng, 6),
            "provider": "nominatim",
            "attribution": "Address © OpenStreetMap contributors",
        }
        _REVERSE_CACHE[cache_key] = (now, result)
        return result
    except Exception:
        # Photon reverse fallback
        try:
            url = f"{settings.PHOTON_BASE_URL.rstrip('/')}/reverse"
            async with httpx.AsyncClient(timeout=settings.GEOCODER_TIMEOUT_SECONDS) as client:
                resp = await client.get(
                    url,
                    params={"lat": lat, "lon": lng},
                    headers={"User-Agent": settings.GEOCODER_USER_AGENT},
                )
                resp.raise_for_status()
                pdata = resp.json()
            feats = pdata.get("features") or []
            if feats:
                props = feats[0].get("properties") or {}
                name = props.get("name") or props.get("street") or props.get("city") or f"{lat:.4f}, {lng:.4f}"
                city = props.get("city") or props.get("county") or ""
                state = props.get("state") or ""
                country = props.get("country") or ""
                parts = [p for p in [name, city, state, country] if p]
                result = {
                    "name": name,
                    "display_name": ", ".join(dict.fromkeys(parts)),
                    "city": city or name,
                    "state": state,
                    "country": country,
                    "latitude": round(lat, 6),
                    "longitude": round(lng, 6),
                    "provider": "photon",
                    "attribution": "Address © OpenStreetMap contributors",
                }
                _REVERSE_CACHE[cache_key] = (now, result)
                return result
        except Exception:
            pass

    return {
        "name": f"Pinned Location ({lat:.4f}, {lng:.4f})",
        "display_name": f"Selected Map Coordinates ({lat:.4f}, {lng:.4f})",
        "city": "",
        "state": "",
        "country": "",
        "latitude": round(lat, 6),
        "longitude": round(lng, 6),
        "provider": "coordinates_fallback",
        "attribution": "Reverse geocoder unavailable; using raw coordinates",
    }
