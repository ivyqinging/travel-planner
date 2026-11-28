"""Weather service."""

import httpx
from backend.config import settings


class WeatherService:
    """Service for fetching weather data."""

    async def get_forecast(self, city: str, days: int = 7) -> list[dict]:
        """Get weather forecast for a city."""
        if not settings.weather_api_key:
            return self._mock_forecast(city, days)

        if settings.weather_api_type == "qweather":
            return await self._qweather_forecast(city, days)
        else:
            return await self._openweather_forecast(city, days)

    def _mock_forecast(self, city: str, days: int) -> list[dict]:
        """Generate mock forecast data."""
        conditions = ["晴", "多云", "阴", "小雨", "晴"]
        import random
        return [
            {
                "date": f"2026-06-{9 + i:02d}",
                "condition": conditions[i % len(conditions)],
                "icon": "sunny",
                "temperature_high": 25 + random.randint(0, 10),
                "temperature_low": 15 + random.randint(0, 5),
                "precipitation_probability": random.randint(0, 60),
            }
            for i in range(days)
        ]

    async def _openweather_forecast(self, city: str, days: int) -> list[dict]:
        """Fetch from OpenWeatherMap API."""
        async with httpx.AsyncClient() as client:
            geo_resp = await client.get(
                "https://api.openweathermap.org/geo/1.0/direct",
                params={"q": city, "limit": 1, "appid": settings.weather_api_key},
            )
            geo_resp.raise_for_status()
            geo_data = geo_resp.json()
            if not geo_data:
                return self._mock_forecast(city, days)

            lat, lon = geo_data[0]["lat"], geo_data[0]["lon"]
            fc_resp = await client.get(
                "https://api.openweathermap.org/data/2.5/forecast",
                params={"lat": lat, "lon": lon, "appid": settings.weather_api_key, "units": "metric"},
            )
            fc_resp.raise_for_status()
            fc_data = fc_resp.json()

            # Parse and simplify
            forecast = []
            seen_dates = set()
            for item in fc_data.get("list", []):
                date_str = item["dt_txt"][:10]
                if date_str not in seen_dates and len(forecast) < days:
                    seen_dates.add(date_str)
                    forecast.append({
                        "date": date_str,
                        "condition": item["weather"][0]["description"],
                        "icon": item["weather"][0]["icon"],
                        "temperature_high": item["main"]["temp_max"],
                        "temperature_low": item["main"]["temp_min"],
                        "precipitation_probability": int(item.get("pop", 0) * 100),
                    })
            return forecast

    async def _qweather_forecast(self, city: str, days: int) -> list[dict]:
        """Fetch from 和风天气 API."""
        # TODO: Implement 和风天气 API integration
        return self._mock_forecast(city, days)


weather_service = WeatherService()
