"""Trip management API router."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import Optional

from backend.database import get_db
from backend.models.trip import Trip, DayPlan, ActivityItem, HotelRecommendation, TransportRecommendation
from backend.models.user import UserPreference
from backend.schemas import (
    TripCreateRequest, TripResponse, TripPlanFullResponse,
    DayPlanResponse, ActivityResponse, HotelResponse, TransportResponse,
    PreferenceResponse,
)

router = APIRouter(prefix="/api/trips", tags=["trips"])


def _build_trip_response(trip: Trip) -> TripResponse:
    return TripResponse(
        id=trip.id,
        destination=trip.destination,
        departure_city=trip.departure_city,
        start_date=trip.start_date,
        end_date=trip.end_date,
        total_days=trip.total_days,
        num_adults=trip.num_adults,
        num_children=trip.num_children,
        total_budget=trip.total_budget,
        transport_preference=trip.transport_preference,
        special_requirements=trip.special_requirements,
        status=trip.status,
        created_at=trip.created_at,
    )


def _build_plan_response(trip: Trip, db: Session) -> TripPlanFullResponse:
    """Build a full plan response with all related data."""
    # Load preference
    preference = None
    if trip.user_preference_id:
        pref = db.query(UserPreference).filter(UserPreference.id == trip.user_preference_id).first()
        if pref:
            preference = PreferenceResponse(
                id=pref.id,
                travel_style=pref.travel_style,
                pace=pref.pace,
                food_style=pref.food_style,
                activity_prefs=pref.activity_prefs or [],
                accommodation=pref.accommodation,
                budget_range_min=pref.budget_range_min,
                budget_range_max=pref.budget_range_max,
                created_at=pref.created_at,
            )

    # Build day plans with activities
    day_plans = []
    for dp in trip.day_plans:
        activities = []
        for act in sorted(dp.activities, key=lambda a: a.sort_order or 0):
            activities.append(ActivityResponse(
                id=act.id,
                start_time=act.start_time,
                end_time=act.end_time,
                activity_type=act.activity_type,
                title=act.title,
                description=act.description,
                location_name=act.location_name,
                address=act.address,
                latitude=act.latitude,
                longitude=act.longitude,
                estimated_cost=act.estimated_cost or 0,
                booking_url=act.booking_url,
                notes=act.notes,
            ))
        day_plans.append(DayPlanResponse(
            id=dp.id,
            day_number=dp.day_number,
            date=dp.date,
            weather_summary=dp.weather_summary,
            weather_icon=dp.weather_icon,
            temperature_high=dp.temperature_high,
            temperature_low=dp.temperature_low,
            backup_plan=dp.backup_plan,
            activities=activities,
        ))

    # Build hotel recommendations
    hotels = []
    for h in trip.hotel_recommendations:
        hotels.append(HotelResponse(
            id=h.id,
            hotel_name=h.hotel_name,
            address=h.address,
            latitude=h.latitude,
            longitude=h.longitude,
            price_per_night=h.price_per_night,
            total_price=h.total_price,
            star_rating=h.star_rating or 3,
            amenities=h.amenities or [],
            booking_url=h.booking_url,
            image_url=h.image_url,
            match_score=h.match_score or 0,
        ))

    # Build transport recommendations
    transports = []
    for t in trip.transport_recommendations:
        transports.append(TransportResponse(
            id=t.id,
            transport_type=t.transport_type,
            departure_city=t.departure_city,
            arrival_city=t.arrival_city,
            departure_time=t.departure_time,
            arrival_time=t.arrival_time,
            price=t.price,
            provider=t.provider,
            booking_url=t.booking_url,
            match_score=t.match_score or 0,
            direction=t.notes if t.notes in ("outbound", "return") else None,
        ))

    # Calculate totals
    total_activity_cost = sum(
        a.estimated_cost or 0 for dp in trip.day_plans for a in dp.activities
    )
    total_hotel_cost = sum(h.total_price or 0 for h in trip.hotel_recommendations)
    total_transport_cost = sum(t.price or 0 for t in trip.transport_recommendations)
    total_estimated_cost = total_activity_cost + total_hotel_cost + total_transport_cost
    budget_remaining = max(0, (trip.total_budget or 0) - total_estimated_cost)

    return TripPlanFullResponse(
        trip=_build_trip_response(trip),
        preference=preference,
        day_plans=day_plans,
        hotel_recommendations=hotels,
        transport_recommendations=transports,
        total_estimated_cost=total_estimated_cost,
        budget_remaining=budget_remaining,
    )


@router.post("", response_model=TripResponse)
def create_trip(request: TripCreateRequest, db: Session = Depends(get_db)):
    """Create a new trip."""
    trip = Trip(
        user_preference_id=request.preference_id,
        destination=request.destination,
        departure_city=request.departure_city,
        start_date=request.start_date,
        end_date=request.end_date,
        total_days=request.total_days,
        num_adults=request.num_adults,
        num_children=request.num_children,
        total_budget=request.total_budget,
        transport_preference=request.transport_preference,
        special_requirements=request.special_requirements,
        status="DRAFT",
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return _build_trip_response(trip)


@router.get("", response_model=list[TripResponse])
def list_trips(
    status: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """List all trips, optionally filtered by status."""
    query = db.query(Trip)
    if status:
        query = query.filter(Trip.status == status)
    trips = query.order_by(Trip.created_at.desc()).offset(offset).limit(limit).all()
    return [_build_trip_response(t) for t in trips]


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: str, db: Session = Depends(get_db)):
    """Get a specific trip by ID (brief)."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return _build_trip_response(trip)


@router.get("/{trip_id}/full", response_model=TripPlanFullResponse)
def get_trip_full(trip_id: str, db: Session = Depends(get_db)):
    """Get a trip with its full plan (day plans, activities, hotels, transport)."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return _build_plan_response(trip, db)


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(trip_id: str, request: TripCreateRequest, db: Session = Depends(get_db)):
    """Update a trip."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    for key, value in request.model_dump(exclude_unset=True).items():
        setattr(trip, key, value)
    db.commit()
    db.refresh(trip)
    return _build_trip_response(trip)


@router.delete("/{trip_id}")
def delete_trip(trip_id: str, db: Session = Depends(get_db)):
    """Delete a trip and all related data."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    db.delete(trip)
    db.commit()
    return {"message": "Trip deleted successfully"}
