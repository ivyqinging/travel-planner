"""Map and geocoding service."""

import httpx
from backend.config import settings


class MapService:
    """Service for map operations: geocoding, routing, POI search."""

    AMAP_GEO_URL = "https://restapi.amap.com/v3/geocode/geo"
    AMAP_REVERSE_URL = "https://restapi.amap.com/v3/geocode/regeo"
    AMAP_DIRECTION_URL = "https://restapi.amap.com/v3/direction/driving"
    AMAP_POI_URL = "https://restapi.amap.com/v3/place/text"

    async def geocode(self, address: str) -> dict:
        """Convert an address to coordinates."""
        if not settings.amap_api_key:
            return self._mock_geocode(address)

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                self.AMAP_GEO_URL,
                params={"key": settings.amap_api_key, "address": address},
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") == "1" and data.get("geocodes"):
                loc = data["geocodes"][0]["location"].split(",")
                return {"address": address, "latitude": float(loc[1]), "longitude": float(loc[0])}
            return self._mock_geocode(address)

    def _mock_geocode(self, address: str) -> dict:
        """Return mock geocoding data."""
        # Common Chinese city coordinates (mock)
        city_coords = {
            "北京": (39.9042, 116.4074),
            "上海": (31.2304, 121.4737),
            "广州": (23.1291, 113.2644),
            "深圳": (22.5431, 114.0579),
            "杭州": (30.2741, 120.1551),
            "成都": (30.5728, 104.0668),
            "西安": (34.3416, 108.9398),
            "南京": (32.0603, 118.7969),
            "重庆": (29.4316, 106.9123),
            "武汉": (30.5928, 114.3055),
            "厦门": (24.4798, 118.0894),
            "昆明": (25.0389, 102.7183),
            "三亚": (18.2528, 109.5120),
            "大理": (25.5916, 100.2299),
            "丽江": (26.8721, 100.2299),
            "长沙": (28.2282, 112.9388),
            "青岛": (36.0671, 120.3826),
            "苏州": (31.2990, 120.5853),
        }

        for city_name, coords in city_coords.items():
            if city_name in address:
                return {"address": address, "latitude": coords[0], "longitude": coords[1]}

        # Default: Beijing
        return {"address": address, "latitude": 39.9042, "longitude": 116.4074}

    async def get_route(
        self,
        origin_lat: float,
        origin_lng: float,
        dest_lat: float,
        dest_lng: float,
    ) -> dict:
        """Get driving route between two points."""
        if not settings.amap_api_key:
            return self._mock_route()

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                self.AMAP_DIRECTION_URL,
                params={
                    "key": settings.amap_api_key,
                    "origin": f"{origin_lng},{origin_lat}",
                    "destination": f"{dest_lng},{dest_lat}",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") == "1" and data.get("route", {}).get("paths"):
                path = data["route"]["paths"][0]
                return {
                    "distance_meters": int(path["distance"]),
                    "duration_seconds": int(path["duration"]),
                }
            return self._mock_route()

    def _mock_route(self) -> dict:
        return {"distance_meters": 5000, "duration_seconds": 1200}


map_service = MapService()
