"""
Dynamic itinerary planner — uses real Amap POI data and route distances.
Adapted from user's planning code, refactored for FastAPI integration.
"""
import asyncio
import random
from datetime import date, timedelta, datetime, time
from typing import Optional

from backend.services.amap_service import amap_service


def _safe_float(val, default=0.0) -> float:
    """Safely convert a value to float — handles Amap's inconsistent types."""
    if val is None or val == "":
        return default
    if isinstance(val, (list, tuple)):
        try:
            return float(val[0]) if val else default
        except (ValueError, TypeError):
            return default
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(str(val))
    except (ValueError, TypeError):
        return default


class ItineraryPlanner:
    """Generates a dynamic daily itinerary from real POIs with route planning."""

    async def plan(self, city_data: dict, trip_params: dict, user_profile: dict) -> dict:
        """
        Generate a full itinerary from real POI data.
        city_data: {"sights": [...], "foods": [...], "hotels": [...], "city_center": {...}}
        trip_params: {destination, total_days, total_budget, start_date, ...}
        user_profile: {travel_style, pace, food_style, activity_prefs, accommodation}
        Returns plan_data dict compatible with existing _save_plan_to_db().
        """
        sights = city_data.get("sights", [])
        foods = city_data.get("foods", [])
        hotels = city_data.get("hotels", [])
        city_center = city_data.get("city_center", {})

        total_days = trip_params.get("total_days", 3)
        total_budget = trip_params.get("total_budget", 5000)
        start_date_str = trip_params.get("start_date", str(date.today()))
        destination = trip_params.get("destination", "")
        departure_city = trip_params.get("departure_city", "")
        transport_pref = trip_params.get("transport_preference", "SMART")
        pace = user_profile.get("pace", "MODERATE")
        accommodation_pref = user_profile.get("accommodation", "BNB")

        try:
            start_date_obj = date.fromisoformat(str(start_date_str))
        except (ValueError, TypeError):
            start_date_obj = date.today()

        # If no real data, fall back to nothing
        if not sights and not foods:
            return {
                "summary": f"高德地图中未找到{destination}的POI数据",
                "day_plans": [],
                "hotel_recommendations": [],
                "transport_recommendations": [],
                "total_estimated_cost": 0,
                "tips": ["请确认目的地名称正确，或检查高德API Key配置"],
            }

        # Build daily itinerary
        daily_budget = total_budget / total_days
        day_plans = []

        # Cluster-based daily assignment
        clusters = self._group_by_cluster(sights + foods)
        sorted_clusters = sorted(clusters.values(), key=lambda c: c["count"], reverse=True)

        for day_idx in range(total_days):
            day_date = start_date_obj + timedelta(days=day_idx)
            cluster = sorted_clusters[day_idx % len(sorted_clusters)] if sorted_clusters else None

            day_plan = await self._plan_single_day(
                day_number=day_idx + 1,
                day_date=day_date,
                cluster=cluster,
                all_sights=sights,
                all_foods=foods,
                pace=pace,
                daily_budget=daily_budget,
            )
            day_plans.append(day_plan)

        # Hotel recommendations
        hotel_list = self._select_hotels(hotels, accommodation_pref, total_budget, total_days)

        # Transport recommendations
        # Parse end date for return transport
        end_date_str = trip_params.get("end_date", str(start_date_obj))
        try:
            end_date_obj = date.fromisoformat(str(end_date_str))
        except (ValueError, TypeError):
            end_date_obj = start_date_obj + timedelta(days=total_days)

        transport_list = self._build_transport(
            departure_city, destination, start_date_obj, end_date_obj, total_budget, transport_pref
        )

        # Budget summary
        total_cost = sum(
            a.get("estimated_cost", 0)
            for dp in day_plans
            for a in dp.get("activities", [])
        )
        total_cost += sum(h.get("total_price", 0) for h in hotel_list)
        total_cost += sum(t.get("price", 0) for t in transport_list)

        return {
            "summary": f"本次{destination}{total_days}日游，共{len(sights)}个景点、{len(foods)}家美食可选。"
                       f"每日集中在同一区域，减少奔波。",
            "day_plans": day_plans,
            "hotel_recommendations": hotel_list,
            "transport_recommendations": transport_list,
            "total_estimated_cost": total_cost,
            "tips": [
                "建议提前购买热门景点门票",
                "下载离线地图以防信号不好",
                "根据天气调整户外活动安排",
            ],
        }

    def _group_by_cluster(self, pois: list) -> dict:
        """Group POIs by their cluster_id."""
        groups = {}
        for p in pois:
            cid = p.get("cluster_id", "unknown")
            if cid not in groups:
                groups[cid] = {"id": cid, "pois": [], "count": 0}
            groups[cid]["pois"].append(p)
            groups[cid]["count"] += 1
        return groups

    async def _plan_single_day(self, day_number: int, day_date: date, cluster: Optional[dict],
                                all_sights: list, all_foods: list, pace: str,
                                daily_budget: float) -> dict:
        """Plan a single day's itinerary with route times."""
        if not cluster:
            return {
                "day_number": day_number,
                "date": day_date.isoformat(),
                "activities": [],
                "weather_note": "晴",
                "backup_plan": "室内活动备选",
            }

        cluster_sights = [p for p in cluster["pois"] if p.get("category") == "景点"]
        cluster_foods = [p for p in cluster["pois"] if p.get("category") == "美食"]

        # Sort by rating
        sorted_sights = sorted(cluster_sights, key=lambda x: _safe_float(x.get("rating", "0")), reverse=True)
        sorted_foods = sorted(cluster_foods, key=lambda x: _safe_float(x.get("rating", "0")), reverse=True)

        # Number of activities by pace
        pace_config = {"INTENSE": (3, 3), "MODERATE": (2, 2), "RELAXED": (1, 2)}
        morning_count, afternoon_count = pace_config.get(pace, (2, 2))

        # Morning sights
        morning_sights = sorted_sights[:morning_count]
        # Afternoon sights (exclude morning)
        morning_ids = [s.get("pois_id") for s in morning_sights]
        afternoon_sights = [s for s in sorted_sights if s.get("pois_id") not in morning_ids][:afternoon_count]

        activities = []
        current_time = datetime.combine(day_date, time(8, 0))

        # === MORNING ===
        # Breakfast
        breakfast = self._pick_meal(all_foods, "早餐", daily_budget * 0.05)
        breakfast["start_time"] = current_time.strftime("%H:%M")
        breakfast["end_time"] = (current_time + timedelta(minutes=45)).strftime("%H:%M")
        activities.append(breakfast)
        current_time += timedelta(minutes=45)

        # Morning sightseeing
        for i, sight in enumerate(morning_sights):
            # Travel time from previous location
            if current_time.hour >= 6:
                prev_lat = activities[-1].get("latitude") if activities else None
                prev_lon = activities[-1].get("longitude") if activities else None
                if prev_lat and prev_lon:
                    route = await amap_service.get_route(
                        prev_lon, prev_lat,
                        sight.get("longitude", 0), sight.get("latitude", 0)
                    )
                    travel_min = max(5, route["duration_seconds"] // 60)
                    activities.append(self._make_transport_activity(
                        current_time, travel_min, activities[-1].get("location_name", "上一站"),
                        sight.get("pois_name", "")
                    ))
                    current_time += timedelta(minutes=travel_min)

            # Visit
            duration = sight.get("estimated_duration", 90)
            start_str = current_time.strftime("%H:%M")
            current_time += timedelta(minutes=duration)
            end_str = current_time.strftime("%H:%M")

            cost = _safe_float(sight.get("cost")) if sight.get("cost") else daily_budget * 0.08
            if cost <= 0:
                cost = daily_budget * 0.05

            activities.append({
                "start_time": start_str,
                "end_time": end_str,
                "activity_type": "SIGHTSEEING",
                "title": f"📍 {sight.get('pois_name', '景点')}",
                "description": f"⭐{sight.get('rating', 'N/A')} | {sight.get('address', '')}",
                "location_name": sight.get("pois_name", ""),
                "address": sight.get("address", ""),
                "latitude": sight.get("latitude"),
                "longitude": sight.get("longitude"),
                "estimated_cost": cost,
            })

            # Rest between sights
            if i < len(morning_sights) - 1 and pace != "INTENSE":
                current_time += timedelta(minutes=10)

        # === LUNCH ===
        if current_time.hour < 14:
            lunch_sight_ref = {"latitude": current_time.hour,
                               "longitude": current_time.minute}  # won't match
            # Find nearby food
            nearby_food = self._find_nearby_food(
                all_foods,
                sight=afternoon_sights[0] if afternoon_sights else (morning_sights[-1] if morning_sights else None),
            )
            if not nearby_food and sorted_foods:
                nearby_food = sorted_foods[0]

            if nearby_food and current_time.hour >= 11:
                # Route to restaurant
                if activities:
                    prev_lat = activities[-1].get("latitude")
                    prev_lon = activities[-1].get("longitude")
                    if prev_lat and prev_lon:
                        route = await amap_service.get_route(
                            prev_lon, prev_lat,
                            nearby_food.get("longitude", 0), nearby_food.get("latitude", 0)
                        )
                        travel_min = max(5, route["duration_seconds"] // 60)
                        activities.append(self._make_transport_activity(
                            current_time, travel_min, activities[-1].get("location_name", "当前位置"),
                            nearby_food.get("pois_name", "餐厅")
                        ))
                        current_time += timedelta(minutes=travel_min)

                # Adjust lunch time to be around noon
                if current_time.hour < 11:
                    current_time = current_time.replace(hour=11, minute=30)
                start_str = current_time.strftime("%H:%M")
                current_time += timedelta(minutes=60)
                end_str = current_time.strftime("%H:%M")
                cost = _safe_float(nearby_food.get("cost")) if nearby_food.get("cost") else daily_budget * 0.1
                if cost <= 0:
                    cost = daily_budget * 0.08

                activities.append({
                    "start_time": start_str,
                    "end_time": end_str,
                    "activity_type": "DINING",
                    "title": f"午餐 — {nearby_food.get('pois_name', '餐厅')}",
                    "description": f"⭐{nearby_food.get('rating', 'N/A')} | 人均¥{nearby_food.get('cost', 'N/A')}",
                    "location_name": nearby_food.get("pois_name", ""),
                    "address": nearby_food.get("address", ""),
                    "latitude": nearby_food.get("latitude"),
                    "longitude": nearby_food.get("longitude"),
                    "estimated_cost": cost,
                })
                current_time += timedelta(minutes=15)  # rest after meal

        # === AFTERNOON ===
        for sight in afternoon_sights:
            if current_time.hour >= 17:
                break

            # Route
            if activities:
                prev_lat = activities[-1].get("latitude")
                prev_lon = activities[-1].get("longitude")
                if prev_lat and prev_lon:
                    route = await amap_service.get_route(
                        prev_lon, prev_lat,
                        sight.get("longitude", 0), sight.get("latitude", 0)
                    )
                    travel_min = max(5, route["duration_seconds"] // 60)
                    activities.append(self._make_transport_activity(
                        current_time, travel_min, activities[-1].get("location_name", "当前位置"),
                        sight.get("pois_name", "")
                    ))
                    current_time += timedelta(minutes=travel_min)

            duration = sight.get("estimated_duration", 90)
            start_str = current_time.strftime("%H:%M")
            current_time += timedelta(minutes=duration)
            end_str = current_time.strftime("%H:%M")

            activities.append({
                "start_time": start_str,
                "end_time": end_str,
                "activity_type": "SIGHTSEEING",
                "title": f"📍 {sight.get('pois_name', '景点')}",
                "description": f"⭐{sight.get('rating', 'N/A')} | {sight.get('address', '')}",
                "location_name": sight.get("pois_name", ""),
                "address": sight.get("address", ""),
                "latitude": sight.get("latitude"),
                "longitude": sight.get("longitude"),
                "estimated_cost": daily_budget * 0.06,
            })

        # === DINNER ===
        # Only add dinner in evening. If it's too early, skip to keep schedule clean.
        if current_time.hour >= 17 and sorted_foods:
            dinner_food = sorted_foods[1] if len(sorted_foods) > 1 else sorted_foods[0]
            if activities:
                prev_lat = activities[-1].get("latitude")
                prev_lon = activities[-1].get("longitude")
                if prev_lat and prev_lon:
                    route = await amap_service.get_route(
                        prev_lon, prev_lat,
                        dinner_food.get("longitude", 0), dinner_food.get("latitude", 0)
                    )
                    travel_min = max(5, route["duration_seconds"] // 60)
                    activities.append(self._make_transport_activity(
                        current_time, travel_min, activities[-1].get("location_name", "当前位置"),
                        dinner_food.get("pois_name", "")
                    ))
                    current_time += timedelta(minutes=travel_min)

            start_str = current_time.strftime("%H:%M")
            current_time += timedelta(minutes=75)
            end_str = current_time.strftime("%H:%M")
            cost = _safe_float(dinner_food.get("cost")) if dinner_food.get("cost") else daily_budget * 0.12
            if cost <= 0:
                cost = daily_budget * 0.1

            activities.append({
                "start_time": start_str,
                "end_time": end_str,
                "activity_type": "DINING",
                "title": f"晚餐 — {dinner_food.get('pois_name', '餐厅')}",
                "description": f"⭐{dinner_food.get('rating', 'N/A')} | 人均¥{dinner_food.get('cost', 'N/A')}",
                "location_name": dinner_food.get("pois_name", ""),
                "address": dinner_food.get("address", ""),
                "latitude": dinner_food.get("latitude"),
                "longitude": dinner_food.get("longitude"),
                "estimated_cost": cost,
            })

        return {
            "day_number": day_number,
            "date": day_date.isoformat(),
            "activities": activities,
            "weather_note": random.choice(["晴", "多云", "晴转多云"]),
            "backup_plan": "如遇雨天可改为室内博物馆或购物中心",
        }

    def _make_transport_activity(self, departure_time: datetime, travel_minutes: int,
                                   from_name: str, to_name: str) -> dict:
        """Create a transport placeholder activity."""
        start = departure_time.strftime("%H:%M")
        end = (departure_time + timedelta(minutes=travel_minutes)).strftime("%H:%M")
        mode = "打车" if travel_minutes > 10 else "步行"
        return {
            "start_time": start,
            "end_time": end,
            "activity_type": "TRANSPORT",
            "title": f"🚗 {from_name} → {to_name}（{mode}{travel_minutes}分钟）",
            "description": f"{mode}约{travel_minutes}分钟",
            "location_name": "途中",
            "address": "",
            "latitude": None,
            "longitude": None,
            "estimated_cost": 20 if mode == "打车" else 0,
        }

    def _pick_meal(self, foods: list, label: str, budget: float) -> dict:
        """Pick a high-rated meal."""
        sorted_f = sorted(foods, key=lambda x: _safe_float(x.get("rating", "0")), reverse=True)
        f = sorted_f[0] if sorted_f else {
            "pois_name": "当地早餐", "rating": "4.0", "address": "", "latitude": None, "longitude": None, "cost": str(budget),
        }
        return {
            "activity_type": "DINING",
            "title": f"{label} — {f.get('pois_name', '餐厅')}",
            "description": f"⭐{f.get('rating', 'N/A')}",
            "location_name": f.get("pois_name", ""),
            "address": f.get("address", ""),
            "latitude": f.get("latitude"),
            "longitude": f.get("longitude"),
            "estimated_cost": _safe_float(f.get("cost")) if f.get("cost") and _safe_float(f.get("cost")) > 0 else budget,
        }

    def _is_restaurant(self, food: dict) -> bool:
        """Filter out bars/cafes from meal selection."""
        name = food.get("pois_name", "")
        ptype = food.get("pois_type", "")
        # Exclude bars, coffee shops, tea houses
        exclude = ["酒吧", "咖啡", "茶艺", "茶室", "甜品", "冷饮"]
        for kw in exclude:
            if kw in name or kw in ptype:
                return False
        return True

    def _find_nearby_food(self, foods: list, sight: Optional[dict]) -> Optional[dict]:
        """Find food near a sight (simple: same cluster)."""
        # Filter to actual restaurants first
        restaurants = [f for f in foods if self._is_restaurant(f)]
        if not restaurants:
            restaurants = foods  # fallback to all foods

        if not sight:
            return restaurants[0] if restaurants else None

        sight_cid = sight.get("cluster_id")
        nearby = [f for f in restaurants if f.get("cluster_id") == sight_cid]
        if nearby:
            return max(nearby, key=lambda x: _safe_float(x.get("rating", "0")))
        return restaurants[0] if restaurants else None

    def _select_hotels(self, hotels: list, pref: str, budget: float, days: int) -> list:
        """Select top 3 hotels matching preference."""
        if not hotels:
            return self._mock_hotels(budget, days)

        # Map preference to hotel type keywords
        pref_keywords = {
            "LUXURY": ["五星级", "度假村", "豪华"],
            "FAMILY": ["家庭", "套房", "公寓"],
            "BNB": ["民宿", "客栈", "特色"],
            "HOSTEL": ["青年旅舍", "经济型", "宾馆"],
        }
        keywords = pref_keywords.get(pref, ["酒店"])

        # Score hotels
        scored = []
        for h in hotels:
            score = float(h.get("rating", 0))
            htype = h.get("pois_type", "")
            name = h.get("pois_name", "")
            # Bonus for matching preference
            for kw in keywords:
                if kw in htype or kw in name:
                    score += 1.0
                    break
            scored.append((score, h))

        scored.sort(key=lambda x: x[0], reverse=True)

        nights = max(1, days - 1)
        result = []
        for i, (score, h) in enumerate(scored[:3]):
            price_per_night = _safe_float(h.get("cost")) if h.get("cost") else budget * 0.35 / nights
            if price_per_night <= 0:
                price_per_night = budget * 0.12 / nights
            result.append({
                "hotel_name": h.get("pois_name", ""),
                "address": h.get("address", ""),
                "latitude": h.get("latitude"),
                "longitude": h.get("longitude"),
                "price_per_night": price_per_night,
                "total_price": price_per_night * nights,
                "star_rating": min(5, max(3, 5 - i)),
                "amenities": ["WiFi", "空调"],
                "match_score": min(0.98, max(0.65, (len(scored) - i) / len(scored))),
                "reason": f"⭐{h.get('rating', 'N/A')} | {h.get('address', '')}",
                "booking_url": "https://hotels.ctrip.com/",
                "image_url": "",
            })
        return result

    def _mock_hotels(self, budget: float, days: int) -> list:
        """Fallback hotels if no Amap data."""
        nights = max(1, days - 1)
        return [{
            "hotel_name": "经济酒店", "address": "", "latitude": None, "longitude": None,
            "price_per_night": budget * 0.1 / nights, "total_price": budget * 0.1,
            "star_rating": 3, "amenities": ["WiFi"], "match_score": 0.7,
            "reason": "基础住宿", "booking_url": "https://hotels.ctrip.com/", "image_url": "",
        }]

    def _build_transport(self, dep_city: str, dest: str, start_date: date,
                         end_date: date, budget: float, pref: str) -> list:
        """Build round-trip transport with working booking URLs."""
        transports = []

        # === OUTBOUND ===
        if pref in ("FLIGHT", "SMART"):
            transport_price = budget * 0.12
            transports.append({
                "transport_type": "FLIGHT",
                "departure_city": dep_city,
                "arrival_city": dest,
                "departure_time": datetime.combine(start_date, time(8, 0)).isoformat(),
                "arrival_time": datetime.combine(start_date, time(10, 30)).isoformat(),
                "price": transport_price,
                "provider": random.choice(["中国国航", "东方航空", "南方航空"]),
                "match_score": 0.9,
                "reason": "[去程] 早班机，到达后有充足时间",
                "booking_url": f"https://flights.ctrip.com/booking/{dep_city}-{dest}-day-1.html",
                "direction": "outbound",
            })
        if pref in ("TRAIN", "SMART"):
            transport_price = budget * 0.06
            transports.append({
                "transport_type": "TRAIN",
                "departure_city": dep_city,
                "arrival_city": dest,
                "departure_time": datetime.combine(start_date, time(7, 30)).isoformat(),
                "arrival_time": datetime.combine(start_date, time(12, 0)).isoformat(),
                "price": transport_price,
                "provider": "G字头高铁",
                "match_score": 0.85,
                "reason": "去程高铁，舒适便捷",
                "booking_url": f"https://trains.ctrip.com/booking/{dep_city}-{dest}-day-1.html",
                "direction": "outbound",
            })

        # === RETURN ===
        return_date = end_date
        if pref in ("FLIGHT", "SMART"):
            transport_price = budget * 0.12
            transports.append({
                "transport_type": "FLIGHT",
                "departure_city": dest,
                "arrival_city": dep_city,
                "departure_time": datetime.combine(return_date, time(14, 0)).isoformat(),
                "arrival_time": datetime.combine(return_date, time(16, 30)).isoformat(),
                "price": transport_price,
                "provider": random.choice(["中国国航", "东方航空", "南方航空"]),
                "match_score": 0.9,
                "reason": "返程下午航班，上午可自由活动",
                "booking_url": f"https://flights.ctrip.com/booking/{dest}-{dep_city}-day-1.html",
                "direction": "return",
            })
        if pref in ("TRAIN", "SMART"):
            transport_price = budget * 0.06
            transports.append({
                "transport_type": "TRAIN",
                "departure_city": dest,
                "arrival_city": dep_city,
                "departure_time": datetime.combine(return_date, time(12, 0)).isoformat(),
                "arrival_time": datetime.combine(return_date, time(16, 30)).isoformat(),
                "price": transport_price,
                "provider": "G字头高铁",
                "match_score": 0.85,
                "reason": "返程高铁，下午到家",
                "booking_url": f"https://trains.ctrip.com/booking/{dest}-{dep_city}-day-1.html",
                "direction": "return",
            })

        return transports


# Singleton
itinerary_planner = ItineraryPlanner()
