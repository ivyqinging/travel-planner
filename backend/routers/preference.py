"""Preference quiz API router."""

import json
import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import UserPreference
from backend.schemas import (
    PreferenceQuestion,
    PreferenceSubmitRequest,
    PreferenceResponse,
)

router = APIRouter(prefix="/api/preferences", tags=["preferences"])

# Load quiz questions from seed data
SEED_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "seed_questions.json")


def load_questions() -> list[dict]:
    if os.path.exists(SEED_PATH):
        with open(SEED_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


@router.get("/questions", response_model=list[PreferenceQuestion])
def get_questions():
    """Return the preference quiz questions."""
    return load_questions()


@router.post("/submit", response_model=PreferenceResponse)
def submit_preferences(request: PreferenceSubmitRequest, db: Session = Depends(get_db)):
    """Submit preference quiz answers and create a user preference profile."""
    # Parse answers into structured fields
    parsed = {}
    for answer in request.answers:
        qid = answer.question_id
        ans = answer.answer
        parsed[qid] = ans if isinstance(ans, list) else ans

    # Map question IDs to preference fields
    preference = UserPreference(
        travel_style=parsed.get("travel_style", "BALANCED"),
        pace=parsed.get("pace", "MODERATE"),
        food_style=parsed.get("food_style", "MIXED"),
        activity_prefs=parsed.get("activity_prefs", ["CULTURAL", "FOOD"]),
        accommodation=parsed.get("accommodation", "BNB"),
        budget_range_min=parsed.get("budget_min"),
        budget_range_max=parsed.get("budget_max"),
        custom_notes=parsed.get("custom_notes"),
    )
    db.add(preference)
    db.commit()
    db.refresh(preference)
    return preference


@router.get("/{preference_id}", response_model=PreferenceResponse)
def get_preference(preference_id: str, db: Session = Depends(get_db)):
    """Get a specific preference by ID."""
    pref = db.query(UserPreference).filter(UserPreference.id == preference_id).first()
    if not pref:
        raise HTTPException(status_code=404, detail="Preference not found")
    return pref
