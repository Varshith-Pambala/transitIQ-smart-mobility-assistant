import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure backend root is on sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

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
    """Verify exact example from spec: 20 km, 40 km/L, ₹110/L => 0.5 L, ₹55."""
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

    # Unauthorized check
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # Valid /me check
    me_resp = client.get("/api/auth/me", headers=auth_headers(token))
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "commuter1@example.com"
    assert me_resp.json()["preferences"]["default_mileage_kmpl"] == 40.0

    # Login check
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "commuter1@example.com", "password": "Password123!"},
    )
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()

    # Wrong password
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "commuter1@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401


def test_locations_and_transport_seed_data(client: TestClient):
    locs = client.get("/api/locations/search?q=Kukatpally")
    assert locs.status_code == 200
    assert any(l["name"] == "Kukatpally" for l in locs.json())

    metro = client.get("/api/transport/metro")
    assert metro.status_code == 200
    assert metro.json()["total_stations"] >= 30

    bus = client.get("/api/transport/bus")
    assert bus.status_code == 200
    assert len(bus.json()["routes"]) >= 8

    bikes = client.get("/api/bike/models")
    assert bikes.status_code == 200
    model_names = {b["model_name"] for b in bikes.json()}
    for expected in [
        "Hero Splendor Plus",
        "Honda Shine",
        "Honda SP 125",
        "Bajaj Pulsar 125",
        "Bajaj Pulsar 150",
        "TVS Raider 125",
        "TVS Apache RTR 160",
        "Yamaha FZ",
        "Royal Enfield Classic 350",
    ]:
        assert expected in model_names


def test_bike_calculate_endpoint_and_petrol_prices(client: TestClient):
    auth = register_and_login(client, "biker@example.com", "Kiran")
    headers = auth_headers(auth["token"])

    # Manual petrol price entry
    petrol_resp = client.post(
        "/api/petrol/prices",
        json={"location_name": "Hyderabad", "state": "Telangana", "price_per_litre": 110.0},
        headers=headers,
    )
    assert petrol_resp.status_code == 201
    assert petrol_resp.json()["source_type"] == "manual"

    # Manual distance bike calculation with history saving
    calc_resp = client.post(
        "/api/bike/calculate",
        json={
            "source": "Kukatpally",
            "destination": "HITEC City",
            "distance_km": 20.0,
            "bike_model_name": "Hero Splendor Plus",
            "mileage_kmpl": 40.0,
            "petrol_price_per_litre": 110.0,
            "petrol_location": "Hyderabad",
            "petrol_source_label": "Manual entry",
            "is_round_trip": True,
            "save_to_history": True,
        },
        headers=headers,
    )
    assert calc_resp.status_code == 200
    data = calc_resp.json()
    assert data["one_way_fuel_litres"] == 0.5
    assert data["one_way_cost_inr"] == 55.0
    assert data["round_trip_distance_km"] == 40.0
    assert data["round_trip_fuel_litres"] == 1.0
    assert data["round_trip_cost_inr"] == 110.0
    assert data["saved_history_id"] is not None


def test_journey_search_metro_bus_bike_and_combined(client: TestClient):
    mock_osrm = (11.4, 26, [[17.4849, 78.4138], [17.4435, 78.3772]], "osrm_road_routing", None)
    with patch("app.services.routing_service.fetch_osrm_road_route", new=AsyncMock(return_value=mock_osrm)):
        # Kukatpally -> HITEC City (Metro w/ Ameerpet interchange + Bike)
        resp = client.post(
            "/api/journeys/search",
            json={
                "source": "Kukatpally",
                "destination": "HITEC City",
                "mileage_kmpl": 40.0,
                "petrol_price_per_litre": 110.0,
            },
        )
        assert resp.status_code == 200
        options = resp.json()["options"]
        types = {o["transport_type"] for o in options}
        assert "metro" in types
        assert "bike" in types
        metro = next(o for o in options if o["transport_type"] == "metro")
        assert metro["transfers"] == 1  # Interchange at Ameerpet

        # Kukatpally -> Gachibowli (Bus + Combined Metro+Bus + Bike)
        resp2 = client.post(
            "/api/journeys/search",
            json={"source": "Kukatpally", "destination": "Gachibowli"},
        )
        assert resp2.status_code == 200
        types2 = {o["transport_type"] for o in resp2.json()["options"]}
        assert "bus" in types2
        assert "bike" in types2


def test_budget_expenses_favourites_history_and_user_isolation(client: TestClient):
    user_a = register_and_login(client, "usera@example.com", "User A")
    user_b = register_and_login(client, "userb@example.com", "User B")
    h_a = auth_headers(user_a["token"])
    h_b = auth_headers(user_b["token"])

    # Update User A budget
    b_resp = client.post(
        "/api/budget",
        json={"daily_limit_inr": 100.0, "monthly_limit_inr": 3000.0, "warning_threshold_pct": 80.0},
        headers=h_a,
    )
    assert b_resp.status_code == 200

    # Create expenses for User A
    e1 = client.post(
        "/api/expenses",
        json={"transport_type": "metro", "amount_inr": 45.0, "source": "Kukatpally", "destination": "HITEC City"},
        headers=h_a,
    )
    e2 = client.post(
        "/api/expenses",
        json={"transport_type": "bike", "amount_inr": 45.0, "source": "HITEC City", "destination": "Kukatpally"},
        headers=h_a,
    )
    assert e1.status_code == 201 and e2.status_code == 201
    e1_id = e1.json()["id"]

    # Budget summary check (90 / 100 = 90% >= 80% warning)
    summary = client.get("/api/budget/summary", headers=h_a).json()
    assert summary["today_spent_inr"] == 90.0
    assert summary["daily_remaining_inr"] == 10.0
    assert summary["daily_warning"] is True
    assert summary["daily_exceeded"] is False

    # User B cannot see or delete User A's expense
    b_expenses = client.get("/api/expenses", headers=h_b).json()
    assert len(b_expenses) == 0
    del_attempt = client.delete(f"/api/expenses/{e1_id}", headers=h_b)
    assert del_attempt.status_code == 404

    # Favourites CRUD
    fav = client.post(
        "/api/favourites",
        json={"label": "Office Commute", "source": "Kukatpally", "destination": "HITEC City", "preferred_transport": "metro"},
        headers=h_a,
    )
    assert fav.status_code == 201
    fav_id = fav.json()["id"]
    assert len(client.get("/api/favourites", headers=h_b).json()) == 0
    assert client.delete(f"/api/favourites/{fav_id}", headers=h_a).status_code == 204

    # Language persistence
    lang_upd = client.put("/api/preferences/language", json={"preferred_language": "te"}, headers=h_a)
    assert lang_upd.status_code == 200
    assert client.get("/api/preferences/language", headers=h_a).json()["preferred_language"] == "te"
