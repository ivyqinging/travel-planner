"""Hotel recommendation service. Uses mock data; can integrate with real hotel APIs."""


class HotelService:
    """Service for searching and recommending hotels."""

    async def search_hotels(
        self,
        city: str,
        check_in: str,
        check_out: str,
        budget_per_night: float,
        preference: dict,
        guests: int = 1,
    ) -> list[dict]:
        """Search for hotels matching the criteria."""
        # Mock data — in production, integrate with real hotel APIs (e.g., Booking.com, Ctrip)
        return [
            {
                "hotel_name": f"{city}精选酒店",
                "address": f"{city}市中心商业区",
                "price_per_night": budget_per_night * 0.6,
                "star_rating": 4,
                "amenities": ["免费WiFi", "早餐", "健身房"],
                "match_score": 0.92,
                "reason": "位置优越，性价比高，适合你的出行需求",
            },
            {
                "hotel_name": f"{city}精品民宿",
                "address": f"{city}老城区文化街",
                "price_per_night": budget_per_night * 0.4,
                "star_rating": 3,
                "amenities": ["免费WiFi", "厨房", "洗衣"],
                "match_score": 0.85,
                "reason": "体验当地生活，温馨舒适",
            },
        ]


hotel_service = HotelService()
