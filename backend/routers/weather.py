"""Weather API router."""

from fastapi import APIRouter, Query
from typing import Optional

router = APIRouter(prefix="/api/weather", tags=["weather"])


@router.get("/forecast")
async def get_forecast(
    city: str = Query(..., description="城市名称"),
    days: int = Query(7, description="预报天数"),
):
    """Get weather forecast for a city."""
    # TODO: Integrate with 和风天气 or OpenWeatherMap API
    return {
        "city": city,
        "forecast": [
            {
                "date": "2026-06-09",
                "day_of_week": "周一",
                "condition": "晴",
                "icon": "sunny",
                "temperature_high": 28.0,
                "temperature_low": 18.0,
                "humidity": 55,
                "wind": "东南风 3级",
                "precipitation_probability": 10,
            }
            for _ in range(days)
        ],
        "provider": "mock",
    }


@router.get("/current")
async def get_current_weather(city: str = Query(..., description="城市名称")):
    """Get current weather for a city."""
    return {
        "city": city,
        "condition": "晴",
        "icon": "sunny",
        "temperature": 25.0,
        "feels_like": 26.0,
        "humidity": 50,
        "wind": "南风 2级",
        "provider": "mock",
    }
