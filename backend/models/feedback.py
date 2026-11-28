"""User feedback model."""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from backend.database import Base


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    trip_id = Column(String, ForeignKey("trips.id"), nullable=False)
    activity_id = Column(String, ForeignKey("activity_items.id"), nullable=True)
    feedback_type = Column(String, nullable=False)  # CROWDED, DISLIKE, LIKE, ADJUST
    comment = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
