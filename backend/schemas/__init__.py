from typing import Optional
from pydantic import BaseModel
from datetime import date, time, datetime


# ========== Preference Schemas ==========

class PreferenceQuestion(BaseModel):
    id: str
    question: str
    category: str  # travel_style, pace, food_style, activity, accommodation, budget
    options: list[dict]  # [{"value": "NATURE", "label": "自然风光", "icon": "🏔️"}]


class PreferenceAnswer(BaseModel):
    question_id: str
    answer: str | list[str]


class PreferenceSubmitRequest(BaseModel):
    answers: list[PreferenceAnswer]


class PreferenceResponse(BaseModel):
    id: str
    travel_style: str
    pace: str
    food_style: str
    activity_prefs: list[str]
    accommodation: str
    budget_range_min: Optional[str] = None
    budget_range_max: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ========== Trip Schemas ==========

class TripCreateRequest(BaseModel):
    preference_id: Optional[str] = None
    destination: str
    departure_city: str
    start_date: date
    end_date: date
    total_days: int
    num_adults: int = 1
    num_children: int = 0
    total_budget: float
    transport_preference: str = "SMART"
    special_requirements: Optional[str] = None


class TripResponse(BaseModel):
    id: str
    destination: str
    departure_city: str
    start_date: date
    end_date: date
    total_days: int
    num_adults: int
    num_children: int
    total_budget: float
    transport_preference: str
    special_requirements: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ========== Plan / Result Schemas ==========

class ActivityResponse(BaseModel):
    id: str
    start_time: time
    end_time: time
    activity_type: str
    title: str
    description: Optional[str] = None
    location_name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimated_cost: float
    booking_url: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class DayPlanResponse(BaseModel):
    id: str
    day_number: int
    date: date
    weather_summary: Optional[str] = None
    weather_icon: Optional[str] = None
    temperature_high: Optional[float] = None
    temperature_low: Optional[float] = None
    backup_plan: Optional[str] = None
    activities: list[ActivityResponse] = []

    class Config:
        from_attributes = True


class HotelResponse(BaseModel):
    id: str
    hotel_name: str
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    price_per_night: float
    total_price: float
    star_rating: int
    amenities: list[str] = []
    booking_url: Optional[str] = None
    image_url: Optional[str] = None
    match_score: float

    class Config:
        from_attributes = True


class TransportResponse(BaseModel):
    id: str
    transport_type: str
    departure_city: str
    arrival_city: str
    departure_time: datetime
    arrival_time: datetime
    price: float
    provider: Optional[str] = None
    booking_url: Optional[str] = None
    match_score: float
    direction: Optional[str] = None  # "outbound" or "return"

    class Config:
        from_attributes = True


class TripPlanFullResponse(BaseModel):
    trip: TripResponse
    preference: Optional[PreferenceResponse] = None
    day_plans: list[DayPlanResponse] = []
    hotel_recommendations: list[HotelResponse] = []
    transport_recommendations: list[TransportResponse] = []
    total_estimated_cost: float = 0.0
    budget_remaining: float = 0.0


class PlanGenerateRequest(BaseModel):
    use_real_data: bool = False  # True = use real APIs, False = use mock/AI-generated data


class FeedbackRequest(BaseModel):
    feedback_type: str  # CROWDED, DISLIKE, LIKE, ADJUST
    activity_id: Optional[str] = None
    comment: Optional[str] = None


class PlanStatusResponse(BaseModel):
    trip_id: str
    status: str  # QUEUED, ANALYZING_PREFERENCES, GENERATING_ITINERARY, FINDING_HOTELS, FINDING_TRANSPORT, COMPLETED, FAILED
    progress: float  # 0.0 - 1.0
    message: str
