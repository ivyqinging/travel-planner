"""Trip, DayPlan, ActivityItem, HotelRecommendation, TransportRecommendation models."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, ForeignKey, Time, Date
from sqlalchemy.orm import relationship
from backend.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_preference_id = Column(String, ForeignKey("user_preferences.id"), nullable=True)
    destination = Column(String, nullable=False)
    destination_city = Column(String, nullable=True)
    departure_city = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False)
    num_adults = Column(Integer, default=1)
    num_children = Column(Integer, default=0)
    total_budget = Column(Float, nullable=False)
    transport_preference = Column(String, default="SMART")  # FLIGHT, TRAIN, DRIVE, SMART
    special_requirements = Column(String, nullable=True)
    status = Column(String, default="DRAFT")  # DRAFT, PLANNING, CONFIRMED, IN_PROGRESS, COMPLETED
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    day_plans = relationship("DayPlan", back_populates="trip", cascade="all, delete-orphan")
    hotel_recommendations = relationship("HotelRecommendation", back_populates="trip", cascade="all, delete-orphan")
    transport_recommendations = relationship("TransportRecommendation", back_populates="trip", cascade="all, delete-orphan")


class DayPlan(Base):
    __tablename__ = "day_plans"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    trip_id = Column(String, ForeignKey("trips.id"), nullable=False)
    day_number = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
    weather_summary = Column(String, nullable=True)
    weather_icon = Column(String, nullable=True)
    temperature_high = Column(Float, nullable=True)
    temperature_low = Column(Float, nullable=True)
    backup_plan = Column(String, nullable=True)

    # Relationships
    trip = relationship("Trip", back_populates="day_plans")
    activities = relationship("ActivityItem", back_populates="day_plan", cascade="all, delete-orphan",
                              order_by="ActivityItem.sort_order")


class ActivityItem(Base):
    __tablename__ = "activity_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    day_plan_id = Column(String, ForeignKey("day_plans.id"), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    activity_type = Column(String, nullable=False)  # TRANSPORT, SIGHTSEEING, DINING, REST, SHOPPING, HOTEL
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    location_name = Column(String, nullable=True)
    address = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    estimated_cost = Column(Float, default=0.0)
    booking_url = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    sort_order = Column(Integer, default=0)

    # Relationships
    day_plan = relationship("DayPlan", back_populates="activities")


class HotelRecommendation(Base):
    __tablename__ = "hotel_recommendations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    trip_id = Column(String, ForeignKey("trips.id"), nullable=False)
    hotel_name = Column(String, nullable=False)
    address = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    price_per_night = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    star_rating = Column(Integer, default=3)
    amenities = Column(JSON, default=list)
    booking_url = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    match_score = Column(Float, default=0.0)
    notes = Column(String, nullable=True)

    trip = relationship("Trip", back_populates="hotel_recommendations")


class TransportRecommendation(Base):
    __tablename__ = "transport_recommendations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    trip_id = Column(String, ForeignKey("trips.id"), nullable=False)
    transport_type = Column(String, nullable=False)  # FLIGHT, TRAIN, DRIVE
    departure_city = Column(String, nullable=False)
    arrival_city = Column(String, nullable=False)
    departure_time = Column(DateTime, nullable=False)
    arrival_time = Column(DateTime, nullable=False)
    price = Column(Float, nullable=False)
    provider = Column(String, nullable=True)
    booking_url = Column(String, nullable=True)
    match_score = Column(Float, default=0.0)
    notes = Column(String, nullable=True)

    trip = relationship("Trip", back_populates="transport_recommendations")
