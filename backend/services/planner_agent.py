"""
Core planner orchestrator — coordinates Amap POI search + dynamic itinerary planning.
Falls back to LLM mock data when Amap API key is not configured.
"""
import re
import traceback
from datetime import timedelta, datetime, time

from sqlalchemy.orm import Session

from backend.models.user import UserPreference
from backend.models.trip import DayPlan, ActivityItem, HotelRecommendation, TransportRecommendation
from backend.services.amap_service import amap_service
from backend.services.itinerary_planner import itinerary_planner
from backend.services.llm_service import llm_service


class PlannerOrchestrator:
    """Orchestrates the planning pipeline.

    Priority:
    1. Amap API (real POIs + dynamic routing) — if AMAP_API_KEY is set
    2. LLM service (mock data) — fallback
    """

    async def generate_full_plan(self, trip, db: Session, use_real_data: bool = False) -> dict:
        """Run the full planning pipeline and populate the database."""
        # 1. Build user profile from preference
        user_profile = self._build_user_profile(trip, db)

        # 2. Build trip params
        trip_params = {
            "destination": trip.destination,
            "departure_city": trip.departure_city,
            "start_date": str(trip.start_date),
            "end_date": str(trip.end_date),
            "total_days": trip.total_days,
            "num_adults": trip.num_adults,
            "num_children": trip.num_children,
            "total_budget": trip.total_budget,
            "transport_preference": trip.transport_preference,
            "special_requirements": trip.special_requirements or "",
        }

        # 3. Generate plan
        plan_data = None

        # Try Amap real data first
        if amap_service.is_configured:
            try:
                plan_data = await self._plan_with_amap(
                    trip.destination, trip_params, user_profile
                )
            except Exception as e:
                print(f"Amap planning failed: {e}\n{traceback.format_exc()}")

        # Fallback to LLM mock
        if plan_data is None:
            plan_data = await llm_service.plan_itinerary(
                user_profile=user_profile,
                trip_params=trip_params,
            )

        # 4. Save to database
        self._save_plan_to_db(trip, plan_data, db)

        return plan_data

    async def _plan_with_amap(self, destination: str, trip_params: dict,
                               user_profile: dict) -> dict:
        """Plan using real Amap POI data."""
        city_data = await amap_service.search_city(destination)

        sights_count = len(city_data.get("sights", []))
        foods_count = len(city_data.get("foods", []))
        hotels_count = len(city_data.get("hotels", []))

        if sights_count == 0 and foods_count == 0:
            return None  # Fall back

        plan_data = await itinerary_planner.plan(city_data, trip_params, user_profile)

        plan_data["summary"] = (
            f"从高德地图获取{destination}真实数据："
            f"{sights_count}个景点、{foods_count}家美食、{hotels_count}家酒店。"
            + plan_data.get("summary", "")
        )

        return plan_data

    def _build_user_profile(self, trip, db: Session) -> dict:
        """Build a user profile dict from the trip's associated preference."""
        if trip.user_preference_id:
            pref = db.query(UserPreference).filter(
                UserPreference.id == trip.user_preference_id
            ).first()
            if pref:
                return {
                    "travel_style": pref.travel_style or "BALANCED",
                    "pace": pref.pace or "MODERATE",
                    "food_style": pref.food_style or "MIXED",
                    "activity_prefs": pref.activity_prefs or ["CULTURAL", "FOOD"],
                    "accommodation": pref.accommodation or "BNB",
                    "budget_range": f"{pref.budget_range_min or 0}-{pref.budget_range_max or trip.total_budget}",
                }
        return {
            "travel_style": "BALANCED",
            "pace": "MODERATE",
            "food_style": "MIXED",
            "activity_prefs": ["CULTURAL", "FOOD"],
            "accommodation": "BNB",
            "budget_range": f"0-{trip.total_budget}",
        }

    def _save_plan_to_db(self, trip, plan_data: dict, db: Session):
        """Save the generated plan to the database."""
        # Clear existing plan data
        for dp in list(trip.day_plans):
            db.delete(dp)
        for hr in list(trip.hotel_recommendations):
            db.delete(hr)
        for tr in list(trip.transport_recommendations):
            db.delete(tr)
        db.flush()

        # Save day plans
        for dp_data in plan_data.get("day_plans", []):
            day_date = trip.start_date + timedelta(days=dp_data["day_number"] - 1)
            day_plan = DayPlan(
                trip_id=trip.id,
                day_number=dp_data["day_number"],
                date=day_date,
                weather_summary=dp_data.get("weather_note"),
                temperature_high=dp_data.get("temperature_high"),
                temperature_low=dp_data.get("temperature_low"),
                backup_plan=dp_data.get("backup_plan"),
            )
            db.add(day_plan)
            db.flush()

            for i, act_data in enumerate(dp_data.get("activities", [])):
                activity = ActivityItem(
                    day_plan_id=day_plan.id,
                    start_time=_parse_time(act_data.get("start_time", "09:00")),
                    end_time=_parse_time(act_data.get("end_time", "10:00")),
                    activity_type=act_data.get("activity_type", "SIGHTSEEING"),
                    title=act_data.get("title", ""),
                    description=act_data.get("description", ""),
                    location_name=act_data.get("location_name", ""),
                    address=act_data.get("address", ""),
                    latitude=act_data.get("latitude"),
                    longitude=act_data.get("longitude"),
                    estimated_cost=float(act_data.get("estimated_cost", 0)),
                    booking_url=act_data.get("booking_url"),
                    notes=act_data.get("notes"),
                    sort_order=i,
                )
                db.add(activity)

        # Save hotel recommendations
        nights = max(1, trip.total_days - 1)
        for h_data in plan_data.get("hotel_recommendations", []):
            hotel = HotelRecommendation(
                trip_id=trip.id,
                hotel_name=h_data.get("hotel_name", ""),
                address=h_data.get("address", ""),
                latitude=h_data.get("latitude"),
                longitude=h_data.get("longitude"),
                price_per_night=float(h_data.get("price_per_night", 0)),
                total_price=float(h_data.get("price_per_night", 0)) * nights,
                star_rating=int(h_data.get("star_rating", 3)),
                amenities=h_data.get("amenities", []),
                booking_url=h_data.get("booking_url"),
                image_url=h_data.get("image_url"),
                match_score=float(h_data.get("match_score", 0.8)),
                notes=h_data.get("reason", ""),
            )
            db.add(hotel)

        # Save transport recommendations
        for t_data in plan_data.get("transport_recommendations", []):
            dep_time = t_data.get("departure_time")
            arr_time = t_data.get("arrival_time")
            if isinstance(dep_time, str):
                try:
                    dep_time = datetime.fromisoformat(dep_time)
                except (ValueError, TypeError):
                    dep_time = datetime.now()
            if isinstance(arr_time, str):
                try:
                    arr_time = datetime.fromisoformat(arr_time)
                except (ValueError, TypeError):
                    arr_time = datetime.now()

            transport = TransportRecommendation(
                trip_id=trip.id,
                transport_type=t_data.get("transport_type", "FLIGHT"),
                departure_city=t_data.get("departure_city", trip.departure_city),
                arrival_city=t_data.get("arrival_city", trip.destination),
                departure_time=dep_time or datetime.now(),
                arrival_time=arr_time or datetime.now(),
                price=float(t_data.get("price", 0)),
                provider=t_data.get("provider", ""),
                booking_url=t_data.get("booking_url"),
                match_score=float(t_data.get("match_score", 0.8)),
                notes=t_data.get("direction", "") if not t_data.get("reason") else t_data.get("direction", ""),
            )
            db.add(transport)

        trip.status = "CONFIRMED"
        db.commit()


def _parse_time(time_str: str) -> time:
    """Parse time string to Python time object."""
    if not time_str:
        return time(9, 0)
    time_str = str(time_str).strip()
    match = re.match(r'^(\d{1,2}):(\d{1,2})$', time_str)
    if match:
        h, m = int(match.group(1)), int(match.group(2))
        return time(h, m)
    match = re.match(r'^(\d{1,2}):(\d{1,2}):(\d{1,2})$', time_str)
    if match:
        h, m, s = int(match.group(1)), int(match.group(2)), int(match.group(3))
        return time(h, m, s)
    return time(9, 0)


# Singleton
planner_orchestrator = PlannerOrchestrator()
