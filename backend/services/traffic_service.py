"""Traffic condition service."""


class TrafficService:
    """Service for real-time traffic conditions."""

    async def get_traffic(
        self,
        origin_lat: float,
        origin_lng: float,
        dest_lat: float,
        dest_lng: float,
    ) -> dict:
        """Get traffic conditions between two points."""
        # Mock data — in production integrate with Amap Traffic API
        return {
            "distance_meters": 5000,
            "duration_minutes": 25,
            "traffic_condition": "畅通",
            "suggested_departure": "随时出发",
        }

    async def estimate_travel_time(
        self,
        activities: list[dict],
    ) -> list[dict]:
        """Estimate travel time between consecutive activities."""
        results = []
        for i in range(len(activities) - 1):
            travel = await self.get_traffic(
                activities[i].get("latitude", 0),
                activities[i].get("longitude", 0),
                activities[i + 1].get("latitude", 0),
                activities[i + 1].get("longitude", 0),
            )
            results.append({
                "from": activities[i].get("title"),
                "to": activities[i + 1].get("title"),
                **travel,
            })
        return results


traffic_service = TrafficService()
