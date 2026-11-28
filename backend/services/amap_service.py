"""
Amap (Gaode) POI search service — real data for any Chinese city or scenic spot.
Supports both city-level search and national keyword fallback for non-city destinations.
"""
import asyncio
import math
import httpx
from typing import Optional
from backend.config import settings


class AmapService:
    """Search real POIs via Amap API with adaptive grid clustering."""

    BASE_URL = "https://restapi.amap.com/v3"

    SIGHT_TYPES = "风景名胜|公园广场|博物馆|展览馆|动物园|植物园|寺庙道观|教堂|古迹遗址|海滩|湖泊"
    FOOD_TYPES = "中餐厅|外国餐厅|快餐厅|咖啡厅|酒吧|茶艺馆|甜品店|特色/地方风味|火锅|烧烤"
    HOTEL_TYPES = "五星级酒店|四星级酒店|三星级酒店|经济型酒店|宾馆|旅馆|青年旅舍|民宿|度假村"

    # Duration estimates by POI type (minutes)
    DURATION_ESTIMATES = {
        "博物馆": 120, "展览馆": 90, "动物园": 150, "植物园": 120,
        "风景名胜": 120, "公园广场": 60, "寺庙道观": 60, "教堂": 30,
        "古迹遗址": 90, "海滩": 180, "湖泊": 90, "度假村": 240,
        "中餐厅": 60, "外国餐厅": 75, "快餐厅": 30, "咖啡厅": 45,
        "酒吧": 90, "茶艺馆": 60, "甜品店": 30, "火锅": 90, "烧烤": 75,
    }

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.amap_api_key
        self._cache = {}

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key != "your_amap_api_key_here")

    async def search_city(self, city: str) -> dict:
        """Full city search: sights + foods + hotels in parallel."""
        if not self.is_configured:
            return {"sights": [], "foods": [], "hotels": [], "error": "API key not set"}

        cache_key = f"city_{city}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        sights, foods, hotels = await asyncio.gather(
            self._search_pois(city, self.SIGHT_TYPES, "景点", max_pages=3),
            self._search_pois(city, self.FOOD_TYPES, "美食", max_pages=2),
            self._search_pois(city, self.HOTEL_TYPES, "酒店", max_pages=2),
        )

        clustered_sights = self._add_location_clusters(sights, city)
        clustered_foods = self._add_location_clusters(foods, city)

        result = {
            "sights": clustered_sights,
            "foods": clustered_foods,
            "hotels": hotels,
            "city_center": self._get_city_center(city),
        }
        self._cache[cache_key] = result
        return result

    async def _search_pois(self, city: str, types: str, category: str, max_pages: int = 3) -> list:
        """Search with fallback: city search → national keyword search."""
        per_page = 20

        async with httpx.AsyncClient(timeout=15.0) as client:
            # Try 1: city-limited
            pois = await self._fetch_pages(client, city, types, category, per_page, max_pages,
                                            use_city=True, keyword=None)
            if pois:
                return pois

            # Try 2: keyword search (for non-city destinations like 鼓浪屿)
            print(f"City '{city}' returned 0, trying national keyword search...")
            pois = await self._fetch_pages(client, city, types, category, per_page, max_pages,
                                            use_city=False, keyword=city)
            return pois

    async def _fetch_pages(self, client, city, types, category, per_page, max_pages,
                            use_city: bool, keyword: Optional[str]) -> list:
        """Fetch POI pages with given search strategy."""
        pois = []
        for page in range(1, max_pages + 1):
            params = {
                "key": self.api_key,
                "types": types,
                "offset": str(per_page),
                "page": str(page),
                "extensions": "all",
                "output": "json",
                "sortrule": "weight",
            }
            if use_city:
                params["city"] = city
                params["citylimit"] = "true"
            elif keyword:
                params["keywords"] = keyword

            try:
                response = await client.get(f"{self.BASE_URL}/place/text", params=params)
                response.raise_for_status()
                data = response.json()

                if data.get("status") != "1":
                    break

                page_pois = data.get("pois", [])
                if not page_pois:
                    break

                for item in page_pois:
                    lon, lat = self._parse_location(item.get("location", ""))
                    biz = item.get("biz_ext", {})

                    poi = {
                        "pois_id": item.get("id", ""),
                        "pois_name": item.get("name", ""),
                        "category": category,
                        "pois_type": item.get("type", ""),
                        "longitude": lon,
                        "latitude": lat,
                        "address": item.get("address", ""),
                        "rating": self._safe_get_str(biz, "rating", "0"),
                        "cost": self._safe_get_str(biz, "cost", ""),
                        "opentime": biz.get("opentime", ""),
                        "city": city,
                        "pois_photos": [{"pois_photos_url": p["url"]}
                                        for p in item.get("photos", []) if p.get("url")],
                        "estimated_duration": self._estimate_duration(item.get("type", ""), category),
                    }
                    pois.append(poi)

                total_count = int(data.get("count", 0))
                if len(pois) >= total_count or len(page_pois) < per_page:
                    break

                if page < max_pages:
                    await asyncio.sleep(0.15)

            except Exception as e:
                print(f"Amap search error (page {page}): {e}")
                break

        return pois

    def _parse_location(self, location_str: str) -> tuple:
        if location_str and "," in location_str:
            try:
                lon, lat = location_str.split(",", 1)
                return float(lon), float(lat)
            except (ValueError, TypeError):
                pass
        return 0.0, 0.0

    def _estimate_duration(self, poi_type: str, category: str) -> int:
        for keyword, minutes in self.DURATION_ESTIMATES.items():
            if keyword in poi_type:
                return minutes
        return 90 if category == "景点" else 60

    @staticmethod
    def _safe_get_str(obj: dict, key: str, default: str = "") -> str:
        val = obj.get(key, default)
        if val is None:
            return default
        if isinstance(val, (list, tuple)):
            return str(val[0]) if val else default
        return str(val) if not isinstance(val, str) else val

    def _add_location_clusters(self, pois: list, city: str) -> list:
        """Adaptive grid clustering."""
        if not pois or len(pois) < 10:
            for p in pois:
                p["cluster_id"] = "all"
                p["cluster_size"] = len(pois)
            return pois

        grid_size = self._get_grid_size(city)
        clusters = {}
        for poi in pois:
            if poi["longitude"] == 0:
                continue
            gx = math.floor(poi["longitude"] / grid_size)
            gy = math.floor(poi["latitude"] / grid_size)
            gkey = f"{gx},{gy}"
            poi["_gk"] = gkey
            if gkey not in clusters:
                clusters[gkey] = {"center_lon": poi["longitude"], "center_lat": poi["latitude"],
                                   "count": 0, "poi_ids": []}
            clusters[gkey]["count"] += 1
            clusters[gkey]["poi_ids"].append(poi["pois_id"])

        min_poi = 5
        merged = {}
        for gkey, c in clusters.items():
            if c["count"] >= min_poi:
                merged[gkey] = gkey
            else:
                n = self._find_nearest_large(gkey, clusters, min_poi)
                if n:
                    clusters[n]["count"] += c["count"]
                    clusters[n]["poi_ids"].extend(c["poi_ids"])
                    merged[gkey] = n
                else:
                    merged[gkey] = gkey

        for p in pois:
            gk = p.pop("_gk", None)
            if gk and gk in merged:
                p["cluster_id"] = merged[gk]
                p["cluster_size"] = clusters.get(merged[gk], {}).get("count", 1)
            else:
                p["cluster_id"] = "isolated"
                p["cluster_size"] = 1
        return pois

    def _get_grid_size(self, city: str) -> float:
        mega = ["北京", "上海", "广州", "深圳"]
        large = ["成都", "重庆", "杭州", "南京", "武汉", "天津", "苏州", "西安"]
        if any(c in city for c in mega):
            return 0.007
        elif any(c in city for c in large):
            return 0.01
        return 0.015

    def _find_nearest_large(self, key: str, clusters: dict, min_poi: int) -> Optional[str]:
        try:
            x1, y1 = map(int, key.split(","))
            for r in range(1, 4):
                for dx in range(-r, r + 1):
                    for dy in range(-r, r + 1):
                        if dx == 0 and dy == 0:
                            continue
                        nk = f"{x1 + dx},{y1 + dy}"
                        if nk in clusters and clusters[nk]["count"] >= min_poi:
                            return nk
        except (ValueError, TypeError):
            pass
        return None

    def _get_city_center(self, city: str) -> dict:
        centers = {
            "北京": (116.4074, 39.9042), "上海": (121.4737, 31.2304),
            "广州": (113.2644, 23.1291), "深圳": (114.0579, 22.5431),
            "杭州": (120.1551, 30.2741), "成都": (104.0668, 30.5728),
            "西安": (108.9398, 34.3416), "南京": (118.7969, 32.0603),
            "厦门": (118.0894, 24.4798), "昆明": (102.7183, 25.0389),
            "三亚": (109.5120, 18.2528), "大理": (100.2299, 25.5916),
            "丽江": (100.2299, 26.8721), "重庆": (106.9123, 29.4316),
            "武汉": (114.3055, 30.5928), "长沙": (112.9388, 28.2282),
            "青岛": (120.3826, 36.0671), "苏州": (120.5853, 31.2990),
            "西双版纳": (100.7976, 22.0099), "桂林": (110.2902, 25.2736),
            "拉萨": (91.1320, 29.6604), "哈尔滨": (126.6424, 45.7567),
            "贵阳": (106.7135, 26.6470), "南宁": (108.3200, 22.8240),
            "海口": (110.3308, 20.0319), "大连": (121.6186, 38.9140),
            "鼓浪屿": (118.0675, 24.4479), "张家界": (110.4791, 29.1181),
        }
        lon, lat = centers.get(city, (116.4074, 39.9042))
        return {"longitude": lon, "latitude": lat}

    async def get_route(self, origin_lon: float, origin_lat: float,
                        dest_lon: float, dest_lat: float) -> dict:
        if not self.is_configured or origin_lon == 0 or dest_lon == 0:
            return self._mock_route(origin_lon, origin_lat, dest_lon, dest_lat)

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                r = await client.get(f"{self.BASE_URL}/direction/driving", params={
                    "key": self.api_key,
                    "origin": f"{origin_lon},{origin_lat}",
                    "destination": f"{dest_lon},{dest_lat}",
                    "extensions": "base",
                })
                r.raise_for_status()
                data = r.json()
                if data.get("status") == "1" and data.get("route", {}).get("paths"):
                    path = data["route"]["paths"][0]
                    return {"distance_meters": int(path["distance"]),
                            "duration_seconds": int(path["duration"])}
            except Exception as e:
                print(f"Route error: {e}")
        return self._mock_route(origin_lon, origin_lat, dest_lon, dest_lat)

    def _mock_route(self, olon, olat, dlon, dlat) -> dict:
        import math as m
        R = 6371000
        phi1, phi2 = m.radians(olat), m.radians(dlat)
        dphi, dlam = m.radians(dlat - olat), m.radians(dlon - olon)
        a = m.sin(dphi / 2) ** 2 + m.cos(phi1) * m.cos(phi2) * m.sin(dlam / 2) ** 2
        dist = int(R * 2 * m.atan2(m.sqrt(a), m.sqrt(1 - a)))
        return {"distance_meters": dist, "duration_seconds": int(dist / 10)}


amap_service = AmapService()
