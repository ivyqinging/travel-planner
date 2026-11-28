"""Flight/train transport service. Uses mock data; can integrate with real APIs."""


class FlightService:
    """Service for searching flights and train tickets."""

    async def search_transport(
        self,
        departure_city: str,
        arrival_city: str,
        date: str,
        transport_type: str,
        budget: float,
        passengers: int = 1,
    ) -> list[dict]:
        """Search for flights or trains matching the criteria."""
        if transport_type == "TRAIN":
            return self._mock_trains(departure_city, arrival_city, date, budget, passengers)
        return self._mock_flights(departure_city, arrival_city, date, budget, passengers)

    def _mock_flights(self, dep: str, arr: str, date: str, budget: float, pax: int) -> list[dict]:
        return [
            {
                "transport_type": "FLIGHT",
                "departure_city": dep,
                "arrival_city": arr,
                "departure_time": f"{date}T08:00:00",
                "arrival_time": f"{date}T10:30:00",
                "price": budget * 0.3 / pax,
                "provider": "中国国航 CA1234",
                "match_score": 0.90,
                "reason": "早班机，到达后有充足时间开始行程",
            },
            {
                "transport_type": "FLIGHT",
                "departure_city": dep,
                "arrival_city": arr,
                "departure_time": f"{date}T14:00:00",
                "arrival_time": f"{date}T16:30:00",
                "price": budget * 0.25 / pax,
                "provider": "东方航空 MU5678",
                "match_score": 0.82,
                "reason": "下午出发，价格更优惠",
            },
        ]

    def _mock_trains(self, dep: str, arr: str, date: str, budget: float, pax: int) -> list[dict]:
        return [
            {
                "transport_type": "TRAIN",
                "departure_city": dep,
                "arrival_city": arr,
                "departure_time": f"{date}T07:30:00",
                "arrival_time": f"{date}T12:00:00",
                "price": budget * 0.15 / pax,
                "provider": "G123 高铁",
                "match_score": 0.88,
                "reason": "高铁准时舒适，沿途可欣赏风景",
            },
        ]


flight_service = FlightService()
