"""User preference model for storing travel style quiz results."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, JSON
from backend.database import Base


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    travel_style = Column(String, nullable=False)  # NATURE, CITY, BALANCED
    pace = Column(String, nullable=False)  # INTENSE, RELAXED, MODERATE
    food_style = Column(String, nullable=False)  # STREET, FINE_DINING, MIXED
    activity_prefs = Column(JSON, nullable=False)  # ["CULTURAL", "ADVENTURE", "SHOPPING", "FOOD"]
    accommodation = Column(String, nullable=False)  # LUXURY, FAMILY, BNB, HOSTEL
    budget_range_min = Column(String, nullable=True)
    budget_range_max = Column(String, nullable=True)
    custom_notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
