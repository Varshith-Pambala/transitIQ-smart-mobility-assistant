from datetime import date, datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    phone = Column(String(30), nullable=True)
    home_city = Column(String(100), default="Hyderabad", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    budget = relationship("Budget", back_populates="user", uselist=False, cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    expenses = relationship("Expense", back_populates="user", cascade="all, delete-orphan")
    journey_history = relationship("JourneyHistory", back_populates="user", cascade="all, delete-orphan")
    favourites = relationship("Favourite", back_populates="user", cascade="all, delete-orphan")


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    city = Column(String(100), nullable=False, index=True)
    state = Column(String(100), nullable=False, index=True)
    area_type = Column(String(60), default="hub", nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    is_metro_available = Column(Boolean, default=False, nullable=False)
    is_bus_available = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        Index("ix_locations_name_city", "name", "city"),
    )


class MetroStation(Base):
    __tablename__ = "metro_stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    code = Column(String(20), nullable=False, unique=True)
    line_name = Column(String(60), nullable=False, index=True)
    line_color = Column(String(30), nullable=False)
    sequence_order = Column(Integer, nullable=False)
    is_interchange = Column(Boolean, default=False, nullable=False)
    interchange_lines = Column(String(120), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)
    first_train_note = Column(String(120), default="~06:00 AM (Check official HMRL notice)", nullable=True)
    last_train_note = Column(String(120), default="~11:00 PM (Check official HMRL notice)", nullable=True)
    operating_days = Column(String(100), default="Daily (Mon–Sun; holidays may vary)", nullable=True)


class BusStop(Base):
    __tablename__ = "bus_stops"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    area = Column(String(120), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    state = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)


class TransportRoute(Base):
    __tablename__ = "transport_routes"

    id = Column(Integer, primary_key=True, index=True)
    route_code = Column(String(40), nullable=False, index=True)
    route_name = Column(String(200), nullable=False)
    transport_type = Column(String(30), nullable=False, index=True)  # metro | bus
    origin_name = Column(String(150), nullable=False, index=True)
    destination_name = Column(String(150), nullable=False, index=True)
    stops_json = Column(Text, nullable=False)  # JSON array of {name, lat, lng}
    distance_km = Column(Float, nullable=False)
    estimated_duration_min = Column(Integer, nullable=False)
    estimated_fare_inr = Column(Float, nullable=False)
    frequency_note = Column(String(200), nullable=True)
    is_curated_estimate = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class BikeModel(Base):
    __tablename__ = "bike_models"

    id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(80), nullable=False, index=True)
    model_name = Column(String(120), nullable=False, index=True)
    engine_cc = Column(Integer, nullable=True)
    fuel_type = Column(String(40), default="Petrol", nullable=False)
    max_riders = Column(Integer, default=2, nullable=False)
    approx_mileage_kmpl = Column(Float, nullable=False)
    mileage_note = Column(String(255), default="Approximate user-editable reference value", nullable=False)
    is_custom = Column(Boolean, default=False, nullable=False)
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PetrolPrice(Base):
    __tablename__ = "petrol_prices"

    id = Column(Integer, primary_key=True, index=True)
    location_name = Column(String(120), nullable=False, index=True)
    state = Column(String(100), nullable=False, index=True)
    price_per_litre = Column(Float, nullable=False)
    price_date = Column(Date, default=date.today, nullable=False, index=True)
    source_type = Column(String(50), default="manual", nullable=False)  # manual | reference_estimate | external_api
    source_note = Column(String(255), nullable=True)
    entered_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    daily_limit_inr = Column(Float, default=200.0, nullable=False)
    monthly_limit_inr = Column(Float, default=4500.0, nullable=False)
    warning_threshold_pct = Column(Float, default=80.0, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="budget")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    transport_type = Column(String(30), nullable=False, index=True)  # metro | bus | bike
    amount_inr = Column(Float, nullable=False)
    expense_date = Column(Date, default=date.today, nullable=False, index=True)
    source = Column(String(150), nullable=True)
    destination = Column(String(150), nullable=True)
    distance_km = Column(Float, nullable=True)
    fuel_litres = Column(Float, nullable=True)
    petrol_price_per_litre = Column(Float, nullable=True)
    mileage_used_kmpl = Column(Float, nullable=True)
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="expenses")

    __table_args__ = (
        Index("ix_expenses_user_date", "user_id", "expense_date"),
    )


class JourneyHistory(Base):
    __tablename__ = "journey_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    source = Column(String(150), nullable=False)
    destination = Column(String(150), nullable=False)
    source_lat = Column(Float, nullable=True)
    source_lng = Column(Float, nullable=True)
    dest_lat = Column(Float, nullable=True)
    dest_lng = Column(Float, nullable=True)
    transport_type = Column(String(30), nullable=False, index=True)  # metro | bus | bike | combined
    distance_km = Column(Float, nullable=False)
    distance_source = Column(String(80), default="curated_estimate", nullable=False)
    estimated_duration_min = Column(Integer, nullable=False)
    estimated_cost_inr = Column(Float, nullable=False)
    transfers = Column(Integer, default=0, nullable=False)
    bike_model_name = Column(String(120), nullable=True)
    mileage_used_kmpl = Column(Float, nullable=True)
    petrol_price_used = Column(Float, nullable=True)
    fuel_required_litres = Column(Float, nullable=True)
    petrol_source_label = Column(String(100), nullable=True)
    rider_count = Column(Integer, default=1, nullable=False)
    is_round_trip = Column(Boolean, default=False, nullable=False)
    instructions_json = Column(Text, nullable=True)
    route_geometry_json = Column(Text, nullable=True)
    journey_date = Column(Date, default=date.today, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="journey_history")

    __table_args__ = (
        Index("ix_history_user_date", "user_id", "journey_date"),
    )


class Favourite(Base):
    __tablename__ = "favourites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(120), nullable=True)
    source = Column(String(150), nullable=False)
    destination = Column(String(150), nullable=False)
    preferred_transport = Column(String(30), default="metro", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="favourites")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    preferred_language = Column(String(10), default="en", nullable=False)  # en | te | hi
    preferred_bike_model = Column(String(120), default="Hero Splendor Plus", nullable=True)
    default_mileage_kmpl = Column(Float, default=40.0, nullable=False)
    preferred_petrol_city = Column(String(120), default="Hyderabad", nullable=False)
    preferred_petrol_price = Column(Float, default=107.41, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="preferences")
