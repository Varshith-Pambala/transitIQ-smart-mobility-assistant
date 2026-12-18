import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.database.migrations import run_sqlite_migrations  # noqa: E402
from app.database.seed import seed_database  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services.bike_service import calculate_bike_metrics  # noqa: E402

TEST_DB_PATH = BACKEND_DIR / "test_transitiq.db"
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"

test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    Base.metadata.create_all(bind=test_engine)
    run_sqlite_migrations(test_engine)
    db = TestingSessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    yield

    test_engine.dispose()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def register_and_login(client: TestClient, email: str, name: str = "Test Commuter") -> dict:
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": "Password123!",
            "home_city": "Hyderabad",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"token": data["access_token"], "user": data["user"]}


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_bike_formula_known_values():
    """Verify exact example: 20 km, 40 km/L, ₹110/L => 0.5 L, ₹55."""
    res = calculate_bike_metrics(distance_km=20.0, mileage_kmpl=40.0, petrol_price_per_litre=110.0, is_round_trip=False)
    assert res["one_way_distance_km"] == 20.0
    assert res["one_way_fuel_litres"] == 0.5
    assert res["one_way_cost_inr"] == 55.0
    assert res["round_trip_distance_km"] == 40.0
    assert res["round_trip_fuel_litres"] == 1.0
    assert res["round_trip_cost_inr"] == 110.0


def test_auth_registration_login_and_me(client: TestClient):
    auth = register_and_login(client, "commuter1@example.com", "Aarav Rao")
    token = auth["token"]

    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    me_resp = client.get("/api/auth/me", headers=auth_headers(token))
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "commuter1@example.com"
    assert me_resp.json()["preferences"]["default_mileage_kmpl"] == 40.0

    login_resp = client.post(
        "/api/auth/login",
        json={"email": "commuter1@example.com", "password": "Password123!"},
    )
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()

    bad_login = client.post(
        "/api/auth/login",
        json={"email": "commuter1@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401


def test_complete_hyderabad_metro_and_bus_planning(client: TestClient):
    metro = client.get("/api/transport/metro")
    assert metro.status_code == 200
    assert metro.json()["total_stations"] >= 57
    station_names = {s["name"] for s in metro.json()["stations"]}
    for required in ["Miyapur", "Kukatpally", "ESI Hospital", "Bharat Nagar", "Ameerpet", "Parade Ground", "Nagole", "HITEC City", "Raidurg", "LB Nagar"]:
        assert required in station_names

    # Direct Metro station-to-station route with interchange
    m_plan = client.get("/api/transport/metro/plan?from_station=ESI Hospital&to_station=HITEC City")
    assert m_plan.status_code == 200
    m_data = m_plan.json()
    assert m_data["transfers"] == 1
    assert "Ameerpet" in m_data["metro_details"]["interchange_stations"]

    # Bus stop search & route plan
    bus = client.get("/api/transport/bus?q=Kukatpally")
    assert bus.status_code == 200
    assert len(bus.json()["stops"]) >= 1

    b_plan = client.get("/api/transport/bus/plan?from_stop=Secunderabad&to_stop=Kukatpally")
    assert b_plan.status_code == 200
    assert b_plan.json()["transport_type"] == "bus"


def test_global_geocoding_and_city_petrol_defaults(client: TestClient):
    mock_nominatim = [
        {
            "id": "osm-999",
            "name": "Times Square",
            "display_name": "Times Square, Manhattan, New York, United States",
            "city": "New York",
            "state": "New York",
            "country": "United States",
            "latitude": 40.7580,
            "longitude": -73.9855,
            "category": "attraction",
            "is_metro_available": False,
            "is_bus_available": False,
            "source": "nominatim",
        }
    ]
    with patch("app.services.geocoding_service._query_nominatim_search", new=AsyncMock(return_value=mock_nominatim)):
        geo = client.get("/api/geocode/search?q=Times Square")
        assert geo.status_code == 200
        assert geo.json()["results"][0]["name"] == "Times Square"

    # City-based petrol lookup
    p_hyd = client.get("/api/petrol/by-city?city=Hyderabad&state=Telangana").json()
    p_vja = client.get("/api/petrol/by-city?city=Vijayawada&state=Andhra Pradesh").json()
    p_blr = client.get("/api/petrol/by-city?city=Bengaluru&state=Karnataka").json()
    assert p_hyd["price_per_litre"] != p_vja["price_per_litre"]
    assert p_blr["price_per_litre"] != p_hyd["price_per_litre"]
    assert p_hyd["is_live"] is False


def test_bike_calculate_alternatives_riders_and_traffic_unavailable(client: TestClient):
    auth = register_and_login(client, "biker2@example.com", "Kiran")
    headers = auth_headers(auth["token"])

    # Invalid rider_count > 2 rejected by Pydantic
    bad_riders = client.post(
        "/api/bike/calculate",
        json={
            "distance_km": 15.0,
            "mileage_kmpl": 40.0,
            "petrol_price_per_litre": 107.41,
            "rider_count": 3,
        },
    )
    assert bad_riders.status_code == 422

    mock_osrm = {
        "routes": [
            {"route_index": 0, "label": "Recommended Road Route", "distance_km": 12.0, "duration_min": 25, "geometry": [[17.4849, 78.4138], [17.4435, 78.3772]]},
            {"route_index": 1, "label": "Alternative Road Route 1", "distance_km": 14.0, "duration_min": 28, "geometry": [[17.4849, 78.4138], [17.45, 78.39], [17.4435, 78.3772]]},
        ],
        "distance_source": "osrm_road_routing",
        "warning": None,
    }
    with patch("app.api.bike_petrol.fetch_osrm_road_routes", new=AsyncMock(return_value=mock_osrm)):
        calc_resp = client.post(
            "/api/bike/calculate",
            json={
                "source": "Custom Start",
                "destination": "Custom End",
                "source_lat": 17.4849,
                "source_lng": 78.4138,
                "dest_lat": 17.4435,
                "dest_lng": 78.3772,
                "bike_model_name": "Hero Splendor Plus",
                "fuel_type": "Petrol",
                "rider_count": 2,
                "mileage_kmpl": 40.0,
                "petrol_price_per_litre": 110.0,
                "is_round_trip": False,
                "save_to_history": True,
            },
            headers=headers,
        )
        assert calc_resp.status_code == 200
        data = calc_resp.json()
        assert data["rider_count"] == 2
        assert len(data["alternative_routes"]) == 2
        assert data["traffic"]["traffic_available"] is False
        assert data["traffic"]["segments"][0]["level"] == "unavailable"


def test_journey_search_global_coordinates_and_user_isolation(client: TestClient):
    mock_osrm = {
        "routes": [
            {"route_index": 0, "label": "Recommended Road Route", "distance_km": 11.4, "duration_min": 26, "geometry": [[17.4849, 78.4138], [17.4435, 78.3772]]},
        ],
        "distance_source": "osrm_road_routing",
        "warning": None,
    }
    with patch("app.services.routing_service.fetch_osrm_road_routes", new=AsyncMock(return_value=mock_osrm)):
        resp = client.post(
            "/api/journeys/search",
            json={
                "source": "Kukatpally Pin",
                "destination": "HITEC Pin",
                "source_lat": 17.4849,
                "source_lng": 78.4138,
                "source_city": "Hyderabad",
                "source_state": "Telangana",
                "dest_lat": 17.4435,
                "dest_lng": 78.3772,
                "dest_city": "Hyderabad",
                "dest_state": "Telangana",
            },
        )
        assert resp.status_code == 200
        types = {o["transport_type"] for o in resp.json()["options"]}
        assert "metro" in types
        assert "bus" in types
        assert "bike" in types

    # Budget + user isolation
    user_a = register_and_login(client, "usera2@example.com", "User A")
    user_b = register_and_login(client, "userb2@example.com", "User B")
    e1 = client.post(
        "/api/expenses",
        json={"transport_type": "metro", "amount_inr": 45.0, "source": "Kukatpally", "destination": "HITEC City"},
        headers=auth_headers(user_a["token"]),
    )
    assert e1.status_code == 201
    assert len(client.get("/api/expenses", headers=auth_headers(user_b["token"])).json()) == 0


def test_cors_headers_for_vercel_and_streamlit(client: TestClient):
    vercel_origin = "https://transit-iq-smart-mobility-assistant.vercel.app"
    preflight = client.options(
        "/api/locations",
        headers={
            "Origin": vercel_origin,
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization,Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == vercel_origin
    assert preflight.headers.get("access-control-allow-credentials") == "true"

    loc_resp = client.get("/api/locations", headers={"Origin": vercel_origin})
    assert loc_resp.status_code == 200
    assert loc_resp.headers.get("access-control-allow-origin") == vercel_origin

