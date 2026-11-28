"""Map & geocoding API router."""

from fastapi import APIRouter, Query, HTTPException
from typing import Optional

router = APIRouter(prefix="/api/map", tags=["map"])


@router.get("/geocode")
async def geocode(address: str = Query(..., description="地址或地名")):
    """Geocode an address to coordinates. Falls back to mock data if no API key configured."""
    # TODO: Integrate with Amap (高德) Geocoding API
    # https://restapi.amap.com/v3/geocode/geo?key=KEY&address=xxx
    return {
        "address": address,
        "latitude": 39.9042,
        "longitude": 116.4074,
        "provider": "mock",
    }


@router.get("/route")
async def get_route(
    origin_lat: float = Query(...),
    origin_lng: float = Query(...),
    dest_lat: float = Query(...),
    dest_lng: float = Query(...),
    mode: str = Query("driving", description="driving, walking, transit"),
):
    """Get route between two points."""
    # TODO: Integrate with Amap Direction API
    return {
        "origin": {"lat": origin_lat, "lng": origin_lng},
        "destination": {"lat": dest_lat, "lng": dest_lng},
        "mode": mode,
        "distance_meters": 5000,
        "duration_seconds": 1200,
        "polyline": [],
        "steps": [],
        "provider": "mock",
    }


@router.get("/poi")
async def search_poi(
    lat: float = Query(...),
    lng: float = Query(...),
    poi_type: str = Query("attraction", description="attraction, restaurant, hotel, shopping"),
    radius: int = Query(5000),
):
    """Search points of interest near a location."""
    # TODO: Integrate with Amap POI Search API
    return {
        "center": {"lat": lat, "lng": lng},
        "radius": radius,
        "type": poi_type,
        "results": [],
        "provider": "mock",
    }
