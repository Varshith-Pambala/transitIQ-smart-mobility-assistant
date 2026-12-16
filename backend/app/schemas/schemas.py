from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# --- Auth & Users ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    phone: Optional[str] = Field(default=None, max_length=30)
    home_city: str = Field(default="Hyderabad", max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=30)
    home_city: Optional[str] = Field(default=None, max_length=100)


class UserPreferenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    preferred_language: str
    preferred_bike_model: Optional[str] = None
    default_mileage_kmpl: float
    preferred_petrol_city: str
    preferred_petrol_price: float


class UserPreferenceUpdate(BaseModel):
    preferred_language: Optional[Literal["en", "te", "hi"]] = None
    preferred_bike_model: Optional[str] = Field(default=None, max_length=120)
    default_mileage_kmpl: Optional[float] = Field(default=None, gt=1, le=150)
    preferred_petrol_city: Optional[str] = Field(default=None, max_length=120)
    preferred_petrol_price: Optional[float] = Field(default=None, gt=10, le=500)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    home_city: str
    created_at: datetime
    preferences: Optional[UserPreferenceOut] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Locations & Global Geocoding ---
class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: str
    state: str
    area_type: str
    latitude: float
    longitude: float
    is_metro_available: bool
    is_bus_available: bool


class ResolvedPlaceOut(BaseModel):
    name: str
    display_name: Optional[str] = None
    city: str = ""
    state: str = ""
    country: str = ""
    latitude: float
    longitude: float
    is_metro_available: bool = False
    is_bus_available: bool = False
    source: str = "resolved"


class MetroStationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    line_name: str
    line_color: str
    sequence_order: int
    is_interchange: bool
    interchange_lines: Optional[str] = None
    latitude: float
    longitude: float
    first_train_note: Optional[str] = None
    last_train_note: Optional[str] = None
    operating_days: Optional[str] = None


class BusStopOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    area: str
    city: str
    state: str
    latitude: float
    longitude: float


# --- Bike & Petrol ---
class BikeModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    brand: str
    model_name: str
    engine_cc: Optional[int] = None
    fuel_type: str = "Petrol"
    max_riders: int = 2
    approx_mileage_kmpl: float
    mileage_note: str
    is_custom: bool


class BikeModelCreate(BaseModel):
    brand: str = Field(default="Custom", min_length=1, max_length=80)
    model_name: str = Field(..., min_length=2, max_length=120)
    engine_cc: Optional[int] = Field(default=None, ge=50, le=2000)
    fuel_type: str = Field(default="Petrol", max_length=40)
    max_riders: int = Field(default=2, ge=1, le=2)
    approx_mileage_kmpl: float = Field(..., gt=5, le=150)


class PetrolPriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_name: str
    state: str
    price_per_litre: float
    price_date: date
    source_type: str
    source_note: Optional[str] = None


class PetrolPriceCreate(BaseModel):
    location_name: str = Field(..., min_length=2, max_length=120)
    state: str = Field(default="Telangana", min_length=2, max_length=100)
    price_per_litre: float = Field(..., gt=10, le=500)
    price_date: Optional[date] = None
    source_note: Optional[str] = Field(default="User-provided manual petrol price", max_length=255)


class BikeCalculateRequest(BaseModel):
    source: Optional[str] = Field(default=None, max_length=200)
    destination: Optional[str] = Field(default=None, max_length=200)
    source_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    source_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    dest_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    dest_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    distance_km: Optional[float] = Field(default=None, gt=0, le=5000)
    bike_model_name: str = Field(default="Custom Bike", max_length=120)
    fuel_type: str = Field(default="Petrol", max_length=40)
    rider_count: int = Field(default=1, ge=1, le=2)
    mileage_kmpl: float = Field(default=40.0, gt=1, le=150)
    petrol_price_per_litre: float = Field(..., gt=10, le=500)
    petrol_location: str = Field(default="Hyderabad", max_length=120)
    petrol_source_label: str = Field(default="User-provided manual rate", max_length=150)
    is_round_trip: bool = False
    save_to_history: bool = False


class BikeCalculateResponse(BaseModel):
    source: Optional[str] = None
    destination: Optional[str] = None
    source_lat: Optional[float] = None
    source_lng: Optional[float] = None
    dest_lat: Optional[float] = None
    dest_lng: Optional[float] = None
    bike_model_name: str
    fuel_type: str = "Petrol"
    rider_count: int = 1
    mileage_kmpl: float
    petrol_price_per_litre: float
    petrol_location: str
    petrol_source_label: str
    one_way_distance_km: float
    round_trip_distance_km: float
    active_distance_km: float
    is_round_trip: bool
    one_way_fuel_litres: float
    round_trip_fuel_litres: float
    active_fuel_litres: float
    one_way_cost_inr: float
    round_trip_cost_inr: float
    active_cost_inr: float
    estimated_duration_min: int
    distance_source: str
    distance_warning: Optional[str] = None
    route_geometry: List[List[float]] = Field(default_factory=list)
    alternative_routes: List[Dict[str, Any]] = Field(default_factory=list)
    traffic: Optional[Dict[str, Any]] = None
    saved_history_id: Optional[int] = None


# --- Journey Search & Comparison ---
class JourneySearchRequest(BaseModel):
    source: str = Field(..., min_length=1, max_length=250)
    destination: str = Field(..., min_length=1, max_length=250)
    source_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    source_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    source_city: Optional[str] = Field(default=None, max_length=120)
    source_state: Optional[str] = Field(default=None, max_length=120)
    dest_lat: Optional[float] = Field(default=None, ge=-90, le=90)
    dest_lng: Optional[float] = Field(default=None, ge=-180, le=180)
    dest_city: Optional[str] = Field(default=None, max_length=120)
    dest_state: Optional[str] = Field(default=None, max_length=120)
    preferred_modes: Optional[List[Literal["metro", "bus", "bike", "combined"]]] = None
    bike_model_name: Optional[str] = None
    rider_count: int = Field(default=1, ge=1, le=2)
    mileage_kmpl: Optional[float] = Field(default=40.0, gt=1, le=150)
    petrol_price_per_litre: Optional[float] = Field(default=None, gt=10, le=500)
    petrol_source_label: Optional[str] = None
    is_round_trip: bool = False
    save_selected_mode: Optional[Literal["metro", "bus", "bike", "combined"]] = None

    @field_validator("destination")
    @classmethod
    def check_distinct(cls, v: str, info):
        src = info.data.get("source")
        src_lat = info.data.get("source_lat")
        dst_lat = info.data.get("dest_lat")
        if src and src.strip().lower() == v.strip().lower() and src_lat is None and dst_lat is None:
            raise ValueError("Source and destination must be different locations.")
        return v


class RoutePoint(BaseModel):
    name: str
    lat: float
    lng: float
    kind: str = "stop"  # start | end | metro | bus | interchange
    line_color: Optional[str] = None
    line_name: Optional[str] = None


class RouteOptionOut(BaseModel):
    transport_type: Literal["metro", "bus", "bike", "combined"]
    route_title: str
    route_subtitle: str
    distance_km: float
    distance_source: str
    distance_note: Optional[str] = None
    estimated_duration_min: int
    estimated_cost_inr: float
    cost_label: str
    transfers: int
    is_estimate: bool = True
    instructions: List[str]
    waypoints: List[RoutePoint]
    route_geometry: List[List[float]]  # [[lat, lng], ...]
    bike_details: Optional[Dict[str, Any]] = None
    metro_details: Optional[Dict[str, Any]] = None
    alternative_routes: List[Dict[str, Any]] = Field(default_factory=list)
    traffic: Optional[Dict[str, Any]] = None


class JourneySearchResponse(BaseModel):
    source: ResolvedPlaceOut
    destination: ResolvedPlaceOut
    options: List[RouteOptionOut]
    unavailable_notes: List[str] = Field(default_factory=list)
    petrol_info: Optional[Dict[str, Any]] = None
    saved_history_id: Optional[int] = None


# --- Budget & Expenses ---
class BudgetUpdate(BaseModel):
    daily_limit_inr: float = Field(..., ge=0, le=100000)
    monthly_limit_inr: float = Field(..., ge=0, le=1000000)
    warning_threshold_pct: float = Field(default=80.0, ge=10, le=100)


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    daily_limit_inr: float
    monthly_limit_inr: float
    warning_threshold_pct: float
    updated_at: datetime


class ExpenseCreate(BaseModel):
    transport_type: Literal["metro", "bus", "bike"]
    amount_inr: float = Field(..., gt=0, le=100000)
    expense_date: Optional[date] = None
    source: Optional[str] = Field(default=None, max_length=150)
    destination: Optional[str] = Field(default=None, max_length=150)
    distance_km: Optional[float] = Field(default=None, ge=0, le=5000)
    fuel_litres: Optional[float] = Field(default=None, ge=0, le=500)
    petrol_price_per_litre: Optional[float] = Field(default=None, ge=0, le=500)
    mileage_used_kmpl: Optional[float] = Field(default=None, ge=0, le=150)
    notes: Optional[str] = Field(default=None, max_length=255)


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    transport_type: str
    amount_inr: float
    expense_date: date
    source: Optional[str] = None
    destination: Optional[str] = None
    distance_km: Optional[float] = None
    fuel_litres: Optional[float] = None
    petrol_price_per_litre: Optional[float] = None
    mileage_used_kmpl: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime


class BudgetSummaryOut(BaseModel):
    daily_limit_inr: float
    monthly_limit_inr: float
    warning_threshold_pct: float
    today_spent_inr: float
    month_spent_inr: float
    daily_remaining_inr: float
    monthly_remaining_inr: float
    daily_utilization_pct: float
    monthly_utilization_pct: float
    daily_warning: bool
    monthly_warning: bool
    daily_exceeded: bool
    monthly_exceeded: bool
    breakdown_by_mode: Dict[str, float]
    daily_trend: List[Dict[str, Any]]


# --- Journey History & Favourites ---
class JourneyHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    destination: str
    source_lat: Optional[float] = None
    source_lng: Optional[float] = None
    dest_lat: Optional[float] = None
    dest_lng: Optional[float] = None
    transport_type: str
    distance_km: float
    distance_source: str
    estimated_duration_min: int
    estimated_cost_inr: float
    transfers: int
    bike_model_name: Optional[str] = None
    mileage_used_kmpl: Optional[float] = None
    petrol_price_used: Optional[float] = None
    fuel_required_litres: Optional[float] = None
    petrol_source_label: Optional[str] = None
    rider_count: int = 1
    is_round_trip: bool
    instructions: List[str] = Field(default_factory=list)
    route_geometry: List[List[float]] = Field(default_factory=list)
    journey_date: date
    created_at: datetime


class FavouriteCreate(BaseModel):
    label: Optional[str] = Field(default=None, max_length=120)
    source: str = Field(..., min_length=1, max_length=150)
    destination: str = Field(..., min_length=1, max_length=150)
    preferred_transport: Literal["metro", "bus", "bike", "combined"] = "metro"


class FavouriteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: Optional[str] = None
    source: str
    destination: str
    preferred_transport: str
    created_at: datetime


class LanguagePreferenceUpdate(BaseModel):
    preferred_language: Literal["en", "te", "hi"]
