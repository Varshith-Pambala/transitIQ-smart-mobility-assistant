"""Centralized REST API client for communicating with the TransitIQ FastAPI backend."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional
import requests
import streamlit as st

DEFAULT_BACKEND_URL = "https://transitiq-backend-42m3.onrender.com"


class ApiError(Exception):
    """Readable error raised when a backend API call fails."""

    def __init__(self, message: str, status_code: int = 0) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def get_api_base_url() -> str:
    """Resolve backend URL from session override, Streamlit secrets, or environment variable."""
    override = st.session_state.get("api_base_url_override")
    if override and isinstance(override, str) and override.strip():
        return override.strip().rstrip("/")

    try:
        secret_url = st.secrets.get("API_BASE_URL", "")
        if secret_url and isinstance(secret_url, str) and secret_url.strip():
            return secret_url.strip().rstrip("/")
    except Exception:
        # st.secrets raises if no secrets.toml exists locally; fall back cleanly.
        pass

    env_url = os.environ.get("API_BASE_URL") or os.environ.get("VITE_API_BASE_URL")
    if env_url and env_url.strip():
        return env_url.strip().rstrip("/")

    return DEFAULT_BACKEND_URL


def _build_headers() -> Dict[str, str]:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    token = st.session_state.get("auth_token")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _request(
    method: str,
    path: str,
    params: Optional[Dict[str, Any]] = None,
    json_body: Optional[Dict[str, Any]] = None,
    timeout: int = 45,
) -> Any:
    base_url = get_api_base_url()
    url = f"{base_url}{path}"
    try:
        resp = requests.request(
            method=method.upper(),
            url=url,
            params=params,
            json=json_body,
            headers=_build_headers(),
            timeout=timeout,
        )
    except requests.exceptions.Timeout as exc:
        raise ApiError(
            "Request timed out. If the Render backend is waking up from sleep, please wait a few seconds and try again.",
            status_code=408,
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise ApiError(
            f"Cannot connect to the TransitIQ backend at {base_url}. Verify the backend URL and ensure the server is running.",
            status_code=0,
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise ApiError(f"Unexpected network error: {exc}", status_code=0) from exc

    if resp.status_code == 204:
        return None

    try:
        payload = resp.json()
    except ValueError:
        payload = None

    if resp.ok:
        return payload

    detail = None
    if isinstance(payload, dict):
        detail = payload.get("detail")
    if isinstance(detail, list) and detail:
        detail = "; ".join(str(item.get("msg", item)) for item in detail)

    if resp.status_code == 401:
        # Clear stale JWT token if unauthorized
        if "auth_token" in st.session_state and path != "/api/auth/login":
            st.session_state.pop("auth_token", None)
            st.session_state.pop("current_user", None)
        raise ApiError(str(detail or "Invalid credentials or expired session. Please log in again."), 401)
    if resp.status_code == 403:
        raise ApiError(str(detail or "You do not have permission to perform this action."), 403)
    if resp.status_code == 404:
        raise ApiError(str(detail or "Requested resource was not found."), 404)
    if resp.status_code >= 500:
        raise ApiError(str(detail or "TransitIQ backend encountered an internal server error."), resp.status_code)

    raise ApiError(str(detail or f"Request failed with status {resp.status_code}."), resp.status_code)


# --- Health ---
def check_health() -> Dict[str, Any]:
    return _request("GET", "/health", timeout=20)


# --- Authentication & Profile ---
def register_user(full_name: str, email: str, password: str, home_city: str = "Hyderabad", phone: str = "") -> Dict[str, Any]:
    return _request(
        "POST",
        "/api/auth/register",
        json_body={
            "full_name": full_name,
            "email": email,
            "password": password,
            "home_city": home_city,
            "phone": phone or None,
        },
    )


def login_user(email: str, password: str) -> Dict[str, Any]:
    return _request("POST", "/api/auth/login", json_body={"email": email, "password": password})


def get_me() -> Dict[str, Any]:
    return _request("GET", "/api/auth/me")


def update_me(full_name: Optional[str] = None, phone: Optional[str] = None, home_city: Optional[str] = None) -> Dict[str, Any]:
    return _request(
        "PUT",
        "/api/auth/me",
        json_body={"full_name": full_name, "phone": phone, "home_city": home_city},
    )


# --- Locations & Global Geocoding ---
def list_locations(state: Optional[str] = None, city: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {}
    if state:
        params["state"] = state
    if city:
        params["city"] = city
    return _request("GET", "/api/locations", params=params or None)


def search_locations(query: str, limit: int = 15) -> List[Dict[str, Any]]:
    return _request("GET", "/api/locations/search", params={"q": query, "limit": limit})


def geocode_search(query: str, limit: int = 8) -> Dict[str, Any]:
    return _request("GET", "/api/geocode/search", params={"q": query, "limit": limit})


def geocode_reverse(lat: float, lng: float) -> Dict[str, Any]:
    return _request("GET", "/api/geocode/reverse", params={"lat": lat, "lng": lng})


# --- Transport (Metro, Bus, Bikes) ---
def get_metro_network(q: Optional[str] = None) -> Dict[str, Any]:
    return _request("GET", "/api/transport/metro", params={"q": q} if q else None)


def plan_metro_route(from_station: str, to_station: str) -> Dict[str, Any]:
    return _request("GET", "/api/transport/metro/plan", params={"from_station": from_station, "to_station": to_station})


def get_bus_network(q: Optional[str] = None) -> Dict[str, Any]:
    return _request("GET", "/api/transport/bus", params={"q": q} if q else None)


def plan_bus_route(from_stop: str, to_stop: str) -> Dict[str, Any]:
    return _request("GET", "/api/transport/bus/plan", params={"from_stop": from_stop, "to_stop": to_stop})


def get_bikes() -> List[Dict[str, Any]]:
    return _request("GET", "/api/transport/bikes")


# --- Journey Planning & Traffic ---
def search_journeys(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/api/journeys/search", json_body=payload)


def get_journey_detail(journey_id: int) -> Dict[str, Any]:
    return _request("GET", f"/api/journeys/{journey_id}")


def get_traffic_status(lat1: float, lng1: float, lat2: float, lng2: float) -> Dict[str, Any]:
    return _request("GET", "/api/traffic/route", params={"lat1": lat1, "lng1": lng1, "lat2": lat2, "lng2": lng2})


# --- Bike & Petrol ---
def list_bike_models(q: Optional[str] = None) -> List[Dict[str, Any]]:
    return _request("GET", "/api/bike/models", params={"q": q} if q else None)


def create_bike_model(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/api/bike/models", json_body=payload)


def calculate_bike(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/api/bike/calculate", json_body=payload)


def list_petrol_prices(state: Optional[str] = None, location: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {}
    if state:
        params["state"] = state
    if location:
        params["location"] = location
    return _request("GET", "/api/petrol/prices", params=params or None)


def get_petrol_by_city(city: Optional[str] = None, state: Optional[str] = None) -> Dict[str, Any]:
    params = {}
    if city:
        params["city"] = city
    if state:
        params["state"] = state
    return _request("GET", "/api/petrol/by-city", params=params or None)


def add_petrol_price(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/api/petrol/prices", json_body=payload)


# --- Budget & Expenses ---
def get_budget() -> Dict[str, Any]:
    return _request("GET", "/api/budget")


def upsert_budget(daily_limit_inr: float, monthly_limit_inr: float, warning_threshold_pct: float) -> Dict[str, Any]:
    return _request(
        "POST",
        "/api/budget",
        json_body={
            "daily_limit_inr": daily_limit_inr,
            "monthly_limit_inr": monthly_limit_inr,
            "warning_threshold_pct": warning_threshold_pct,
        },
    )


def get_budget_summary() -> Dict[str, Any]:
    return _request("GET", "/api/budget/summary")


def list_expenses(
    transport_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> List[Dict[str, Any]]:
    params = {}
    if transport_type:
        params["transport_type"] = transport_type
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    return _request("GET", "/api/expenses", params=params or None)


def create_expense(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("POST", "/api/expenses", json_body=payload)


def delete_expense(expense_id: int) -> None:
    _request("DELETE", f"/api/expenses/{expense_id}")


# --- History & Favourites ---
def list_history(
    transport_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> List[Dict[str, Any]]:
    params = {}
    if transport_type:
        params["transport_type"] = transport_type
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    return _request("GET", "/api/history", params=params or None)


def delete_history_item(journey_id: int) -> None:
    _request("DELETE", f"/api/history/{journey_id}")


def list_favourites() -> List[Dict[str, Any]]:
    return _request("GET", "/api/favourites")


def create_favourite(label: str, source: str, destination: str, preferred_transport: str) -> Dict[str, Any]:
    return _request(
        "POST",
        "/api/favourites",
        json_body={
            "label": label,
            "source": source,
            "destination": destination,
            "preferred_transport": preferred_transport,
        },
    )


def delete_favourite(favourite_id: int) -> None:
    _request("DELETE", f"/api/favourites/{favourite_id}")


# --- User Preferences & Language ---
def get_preferences() -> Dict[str, Any]:
    return _request("GET", "/api/preferences")


def update_preferences(payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request("PUT", "/api/preferences", json_body=payload)


def get_language_preference() -> Dict[str, Any]:
    return _request("GET", "/api/preferences/language")


def update_language_preference(preferred_language: str) -> Dict[str, Any]:
    return _request("PUT", "/api/preferences/language", json_body={"preferred_language": preferred_language})
