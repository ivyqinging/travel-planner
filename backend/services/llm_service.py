"""LLM service — encapsulates calls to the language model API. Falls back to smart mock data generation."""

import httpx
import json
import random
from typing import Optional, AsyncIterator
from datetime import date, timedelta, datetime
from backend.config import settings


class LLMService:
    """Service for interacting with LLM APIs (OpenAI-compatible)."""

    def __init__(self):
        self.api_key = settings.llm_api_key
        self.api_base = settings.llm_api_base.rstrip("/")
        self.model = settings.llm_model

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key != "your_llm_api_key_here")

    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """Send a chat completion request. Returns the full response text."""
        if not self.is_configured:
            return ""

        async with httpx.AsyncClient(timeout=60.0) as client:
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False,
            }
            response = await client.post(
                f"{self.api_base}/chat/completions",
                headers=self._headers(),
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def chat_stream(self, messages: list[dict], temperature: float = 0.7, max_tokens: int = 4096) -> AsyncIterator[str]:
        """Send a streaming chat completion request. Yields content chunks."""
        async with httpx.AsyncClient(timeout=60.0) as client:
            payload = {"model": self.model, "messages": messages, "temperature": temperature,
                       "max_tokens": max_tokens, "stream": True}
            async with client.stream("POST", f"{self.api_base}/chat/completions",
                                     headers=self._headers(), json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        chunk = json.loads(line[6:])
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content

    async def plan_itinerary(self, user_profile: dict, trip_params: dict, weather_data: Optional[list] = None) -> dict:
        """Generate a complete travel itinerary. Falls back to smart mock if no API key."""
        if self.is_configured:
            return await self._llm_plan(user_profile, trip_params, weather_data)
        return self._generate_mock_plan(user_profile, trip_params)

    async def _llm_plan(self, user_profile: dict, trip_params: dict, weather_data=None) -> dict:
        """Use real LLM to generate plan."""
        system_prompt = self._build_planner_system_prompt()
        user_prompt = self._build_planner_user_prompt(user_profile, trip_params, weather_data)
        response_text = await self.chat(
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.8, max_tokens=8192,
        )
        return self._parse_plan_json(response_text)

    def _generate_mock_plan(self, user_profile: dict, trip_params: dict) -> dict:
        """Generate a detailed, realistic mock travel plan in Chinese."""
        destination = trip_params.get("destination", "目的地")
        departure_city = trip_params.get("departure_city", "出发地")
        total_days = trip_params.get("total_days", 3)
        total_budget = trip_params.get("total_budget", 5000)
        start_date_str = trip_params.get("start_date", str(date.today()))
        pace = user_profile.get("pace", "MODERATE")
        food_style = user_profile.get("food_style", "MIXED")
        activity_prefs = user_profile.get("activity_prefs", ["CULTURAL", "FOOD"])
        accommodation = user_profile.get("accommodation", "BNB")
        transport_pref = trip_params.get("transport_preference", "SMART")

        # Destination-specific data
        dest_data = self._get_destination_data(destination)
        # Get city center for coordinate generation
        city_center = self.CITY_CENTERS.get(destination, (39.9042, 116.4074))
        center_lat, center_lng = city_center

        # Parse start date
        try:
            start_date = date.fromisoformat(start_date_str) if isinstance(start_date_str, str) else start_date_str
        except (ValueError, TypeError):
            start_date = date.today()

        # Build activity templates per day
        pace_config = {
            "INTENSE": {"activities": 5, "rest": "短暂休息"},
            "MODERATE": {"activities": 4, "rest": "适当休息"},
            "RELAXED": {"activities": 3, "rest": "充足休息"},
        }
        pc = pace_config.get(pace, pace_config["MODERATE"])

        time_slots = {
            "INTENSE": [("07:30", "09:00"), ("09:30", "12:00"), ("13:00", "14:00"), ("14:30", "17:00"), ("18:30", "20:30")],
            "MODERATE": [("08:30", "09:30"), ("10:00", "12:00"), ("12:00", "14:00"), ("14:30", "17:00"), ("18:00", "20:00")],
            "RELAXED": [("09:00", "10:30"), ("11:00", "12:30"), ("12:30", "15:00"), ("15:30", "17:00"), ("18:00", "20:00")],
        }
        slots = time_slots.get(pace, time_slots["MODERATE"])

        activity_types = ["SIGHTSEEING", "SIGHTSEEING", "DINING", "REST"]
        if "SHOPPING" in activity_prefs:
            activity_types.append("SHOPPING")
        if "CULTURAL" in activity_prefs:
            activity_types.append("SIGHTSEEING")

        day_plans = []
        daily_budget = total_budget / total_days

        for day_idx in range(total_days):
            day_date = start_date + timedelta(days=day_idx)
            activities = []

            # Morning activity
            activities.append({
                "start_time": slots[0][0], "end_time": slots[0][1],
                "activity_type": "DINING",
                "title": f"早餐 — {dest_data['breakfast_spots'][day_idx % len(dest_data['breakfast_spots'])]}",
                "description": f"品尝{destination}当地特色早餐",
                "location_name": dest_data['breakfast_spots'][day_idx % len(dest_data['breakfast_spots'])],
                "address": dest_data['addresses'][day_idx % len(dest_data['addresses'])],
                "estimated_cost": daily_budget * 0.05,
                "latitude": center_lat + random.uniform(-0.015, 0.015),
                "longitude": center_lng + random.uniform(-0.015, 0.015),
            })

            # Morning sightseeing
            attraction = dest_data['attractions'][day_idx % len(dest_data['attractions'])]
            activities.append({
                "start_time": slots[1][0], "end_time": slots[1][1],
                "activity_type": "SIGHTSEEING",
                "title": f"📍 {attraction['name']}",
                "description": attraction['desc'],
                "location_name": attraction['name'],
                "address": attraction.get('address', f"{destination}市区"),
                "latitude": center_lat + random.uniform(-0.02, 0.02),
                "longitude": center_lng + random.uniform(-0.02, 0.02),
                "estimated_cost": attraction.get('ticket', 100),
            })

            # Lunch
            activities.append({
                "start_time": slots[2][0], "end_time": slots[2][1],
                "activity_type": "DINING",
                "title": f"午餐 — {dest_data['lunch_spots'][day_idx % len(dest_data['lunch_spots'])]}",
                "description": "推荐当地人气餐厅",
                "location_name": dest_data['lunch_spots'][day_idx % len(dest_data['lunch_spots'])],
                "address": dest_data['addresses'][(day_idx + 1) % len(dest_data['addresses'])],
                "latitude": center_lat + random.uniform(-0.018, 0.018),
                "longitude": center_lng + random.uniform(-0.018, 0.018),
                "estimated_cost": daily_budget * 0.1,
            })

            # Afternoon activity
            afternoon_slot = slots[3]

            if pc["activities"] >= 4:
                afternoon_attraction = dest_data['attractions'][(day_idx + 1) % len(dest_data['attractions'])]
                activities.append({
                    "start_time": afternoon_slot[0], "end_time": afternoon_slot[1],
                    "activity_type": random.choice(["SIGHTSEEING", "SHOPPING" if "SHOPPING" in activity_prefs else "SIGHTSEEING"]),
                    "title": f"📍 {afternoon_attraction['name']}",
                    "description": afternoon_attraction['desc'],
                    "location_name": afternoon_attraction['name'],
                    "address": afternoon_attraction.get('address', f"{destination}市区"),
                    "latitude": center_lat + random.uniform(-0.025, 0.025),
                    "longitude": center_lng + random.uniform(-0.025, 0.025),
                    "estimated_cost": afternoon_attraction.get('ticket', 50),
                })

            # Rest break (only if there's enough gap between afternoon and dinner)
            afternoon_end = afternoon_slot[1]
            afternoon_end_h = int(afternoon_end.split(":")[0])
            afternoon_end_m = int(afternoon_end.split(":")[1])
            dinner_start_h = int(slots[4][0].split(":")[0])
            rest_start = afternoon_end
            rest_end_h = min(afternoon_end_h + 1, dinner_start_h)

            if rest_end_h - afternoon_end_h >= 1:
                rest_end = f"{rest_end_h:02d}:{afternoon_end_m:02d}"
                activities.append({
                    "start_time": rest_start, "end_time": rest_end,
                    "activity_type": "REST",
                    "title": f"☕ {pc['rest']}",
                    "description": "在附近咖啡馆或休息区放松",
                    "location_name": dest_data['cafes'][day_idx % len(dest_data['cafes'])],
                    "address": dest_data['addresses'][day_idx % len(dest_data['addresses'])],
                    "latitude": center_lat + random.uniform(-0.012, 0.012),
                    "longitude": center_lng + random.uniform(-0.012, 0.012),
                    "estimated_cost": 50,
                })

            # Evening
            activities.append({
                "start_time": slots[4][0], "end_time": slots[4][1],
                "activity_type": "DINING",
                "title": f"晚餐 — {dest_data['dinner_spots'][day_idx % len(dest_data['dinner_spots'])]}",
                "description": f"享受{destination}地道美食",
                "location_name": dest_data['dinner_spots'][day_idx % len(dest_data['dinner_spots'])],
                "address": dest_data['addresses'][(day_idx + 2) % len(dest_data['addresses'])],
                "latitude": center_lat + random.uniform(-0.02, 0.02),
                "longitude": center_lng + random.uniform(-0.02, 0.02),
                "estimated_cost": daily_budget * 0.12,
            })

            day_plans.append({
                "day_number": day_idx + 1,
                "activities": activities,
                "weather_note": random.choice(["晴，适宜出行", "多云，气温适中", "天气晴好"]),
                "backup_plan": f"如遇雨天，可改为参观{destination}博物馆或购物中心",
            })

        # Hotel recommendations
        hotel_budget = total_budget * 0.3 / total_days
        hotel_data = dest_data['hotels']
        hotels = []
        for i, h in enumerate(hotel_data[:3]):
            hotels.append({
                "hotel_name": h['name'],
                "address": h.get('address', f"{destination}市中心"),
                "price_per_night": hotel_budget * (1.0 - i * 0.2),
                "star_rating": max(3, 5 - i),
                "amenities": h.get('amenities', ["WiFi", "空调", "早餐"]),
                "match_score": 0.95 - i * 0.1,
                "reason": h.get('reason', f"地理位置优越，{accommodation_label(accommodation)}风格"),
                "booking_url": "https://www.ctrip.com/hotel/",
                "image_url": "",
                "latitude": center_lat + random.uniform(-0.01, 0.01),
                "longitude": center_lng + random.uniform(-0.01, 0.01),
            })

        # Transport recommendations
        transports = []
        if transport_pref in ("FLIGHT", "SMART"):
            transports.append({
                "transport_type": "FLIGHT",
                "departure_city": departure_city,
                "arrival_city": destination,
                "departure_time": f"{start_date}T08:00:00",
                "arrival_time": f"{start_date}T10:30:00",
                "price": total_budget * 0.15,
                "provider": random.choice(["中国国航", "东方航空", "南方航空"]),
                "match_score": 0.92,
                "reason": "早班机，到达后有充裕时间开始行程",
                "booking_url": "https://flights.ctrip.com/",
            })
        if transport_pref in ("TRAIN", "SMART"):
            transports.append({
                "transport_type": "TRAIN",
                "departure_city": departure_city,
                "arrival_city": destination,
                "departure_time": f"{start_date}T07:30:00",
                "arrival_time": f"{start_date}T12:00:00",
                "price": total_budget * 0.08,
                "provider": "G123 高铁",
                "match_score": 0.88,
                "reason": "高铁舒适准点，适合家庭出行",
                "booking_url": "https://trains.ctrip.com/",
            })

        total_estimated_cost = sum(
            a.get("estimated_cost", 0) for dp in day_plans for a in dp.get("activities", [])
        ) + sum(h.get("price_per_night", 0) * total_days for h in hotels) + sum(t.get("price", 0) for t in transports)

        return {
            "summary": f"本次{destination}{total_days}日游，以{pace_label(pace)}节奏体验{'自然与城市' if user_profile.get('travel_style') == 'BALANCED' else '精彩行程'}。"
                       f"精选{len(hotels)}家住宿和{len(transports)}种交通方案，总预算约¥{total_estimated_cost:,.0f}。",
            "day_plans": day_plans,
            "hotel_recommendations": hotels,
            "transport_recommendations": transports,
            "total_estimated_cost": total_estimated_cost,
            "tips": [
                f"建议提前预订{destination}热门景点门票",
                "随身携带雨具，以防天气变化",
                "下载离线地图，方便在没有网络时导航",
                f"尝试当地特色小吃是体验{destination}文化的好方式",
            ],
        }

    # City center coordinates for map display
    CITY_CENTERS = {
        "北京": (39.9042, 116.4074), "上海": (31.2304, 121.4737), "广州": (23.1291, 113.2644),
        "深圳": (22.5431, 114.0579), "杭州": (30.2741, 120.1551), "成都": (30.5728, 104.0668),
        "西安": (34.3416, 108.9398), "南京": (32.0603, 118.7969), "重庆": (29.4316, 106.9123),
        "武汉": (30.5928, 114.3055), "厦门": (24.4798, 118.0894), "昆明": (25.0389, 102.7183),
        "三亚": (18.2528, 109.5120), "大理": (25.5916, 100.2299), "丽江": (26.8721, 100.2299),
        "长沙": (28.2282, 112.9388), "青岛": (36.0671, 120.3826), "苏州": (31.2990, 120.5853),
    }

    def _get_destination_data(self, city: str) -> dict:
        """Get mock destination data for common Chinese cities."""
        data_map = {
            "北京": {
                "attractions": [
                    {"name": "故宫博物院", "desc": "世界文化遗产，明清皇家宫殿", "address": "东城区景山前街4号", "ticket": 60},
                    {"name": "天安门广场", "desc": "世界上最大的城市广场", "address": "东城区长安街", "ticket": 0},
                    {"name": "颐和园", "desc": "皇家园林，湖光山色美不胜收", "address": "海淀区新建宫门路19号", "ticket": 30},
                    {"name": "八达岭长城", "desc": "万里长城精华段，雄伟壮观", "address": "延庆区G6京藏高速", "ticket": 40},
                    {"name": "天坛公园", "desc": "明清皇帝祭天场所", "address": "东城区天坛内东里7号", "ticket": 15},
                    {"name": "南锣鼓巷", "desc": "北京最古老的街区之一", "address": "东城区南锣鼓巷", "ticket": 0},
                    {"name": "798艺术区", "desc": "当代艺术与工业遗址的结合", "address": "朝阳区酒仙桥路4号", "ticket": 0},
                ],
                "breakfast_spots": ["护国寺小吃", "姚记炒肝", "大懒龙", "庆丰包子铺", "老磁器口豆汁"],
                "lunch_spots": ["全聚德烤鸭", "东来顺涮肉", "花家怡园", "大董烤鸭", "四季民福"],
                "dinner_spots": ["簋街美食街", "什刹海美食街", "前门大街", "王府井小吃街", "三里屯美食区"],
                "cafes": ["胡同咖啡", "故宫角楼咖啡", "PageOne书店咖啡", "798艺术咖啡馆", "什刹海湖畔咖啡"],
                "addresses": ["东城区", "西城区", "朝阳区", "海淀区", "丰台区"],
                "hotels": [
                    {"name": "北京王府井希尔顿", "amenities": ["WiFi", "游泳池", "健身房", "早餐"], "reason": "位于王府井商圈，出行便利"},
                    {"name": "北京胡同四合院民宿", "amenities": ["WiFi", "庭院", "厨房", "自行车"], "reason": "体验老北京胡同文化"},
                    {"name": "北京三里屯洲际", "amenities": ["WiFi", "Spa", "游泳池", "行政酒廊"], "reason": "时尚潮流聚集地"},
                ],
            },
            "上海": {
                "attractions": [
                    {"name": "外滩", "desc": "万国建筑博览群，浦江两岸风光", "address": "黄浦区中山东一路", "ticket": 0},
                    {"name": "东方明珠", "desc": "上海地标，俯瞰浦江全景", "address": "浦东新区世纪大道1号", "ticket": 199},
                    {"name": "豫园", "desc": "明代江南园林，精巧雅致", "address": "黄浦区福佑路168号", "ticket": 40},
                    {"name": "迪士尼乐园", "desc": "梦幻主题乐园", "address": "浦东新区川沙镇", "ticket": 475},
                    {"name": "田子坊", "desc": "里弄里的艺术创意街区", "address": "黄浦区泰康路210弄", "ticket": 0},
                    {"name": "南京路步行街", "desc": "中华第一商业街", "address": "黄浦区南京路", "ticket": 0},
                ],
                "breakfast_spots": ["小杨生煎", "德兴馆", "王家沙", "南翔馒头店", "阿大葱油饼"],
                "lunch_spots": ["绿波廊", "老正兴", "上海老饭店", "光明邨大酒家", "蟹家大院"],
                "dinner_spots": ["外滩源", "新天地", "老码头", "云南南路美食街", "黄河路美食街"],
                "cafes": ["外滩源%Arabica", "武康路咖啡馆", "新天地星巴克", "思南书局咖啡", "滨江大道咖啡"],
                "addresses": ["黄浦区", "浦东新区", "徐汇区", "静安区", "长宁区"],
                "hotels": [
                    {"name": "上海外滩华尔道夫", "amenities": ["WiFi", "Spa", "江景房", "米其林餐厅"], "reason": "外滩核心位置"},
                    {"name": "上海法租界精品民宿", "amenities": ["WiFi", "庭院", "厨房", "法式装潢"], "reason": "感受老上海法租界风情"},
                    {"name": "上海浦东丽思卡尔顿", "amenities": ["WiFi", "游泳池", "行政酒廊", "陆家嘴景观"], "reason": "陆家嘴金融中心"},
                ],
            },
            "成都": {
                "attractions": [
                    {"name": "大熊猫繁育研究基地", "desc": "近距离观察国宝大熊猫", "address": "成华区熊猫大道1375号", "ticket": 55},
                    {"name": "宽窄巷子", "desc": "成都三大历史文化保护区之一", "address": "青羊区宽窄巷子", "ticket": 0},
                    {"name": "锦里古街", "desc": "三国文化特色商业街", "address": "武侯区武侯祠大街231号", "ticket": 0},
                    {"name": "都江堰", "desc": "世界文化遗产，千年水利工程", "address": "都江堰市公园路", "ticket": 80},
                    {"name": "青城山", "desc": "道教名山，幽静秀美", "address": "都江堰市青城山路", "ticket": 90},
                    {"name": "武侯祠", "desc": "三国蜀汉丞相诸葛亮纪念馆", "address": "武侯区武侯祠大街231号", "ticket": 50},
                ],
                "breakfast_spots": ["龙抄手", "赖汤圆", "钟水饺", "韩包子", "肥肠粉"],
                "lunch_spots": ["陈麻婆豆腐", "夫妻肺片", "皇城老妈火锅", "蜀九香火锅", "大蓉和"],
                "dinner_spots": ["锦里小吃街", "玉林路美食街", "建设路夜市", "太古里美食区", "九眼桥酒吧街"],
                "cafes": ["人民公园鹤鸣茶社", "太古里星巴克", "無早咖啡", "宽窄巷子星巴克", "镗钯街咖啡馆"],
                "addresses": ["青羊区", "武侯区", "锦江区", "成华区", "金牛区"],
                "hotels": [
                    {"name": "成都博舍酒店", "amenities": ["WiFi", "Spa", "游泳池", "米其林餐厅"], "reason": "太古里核心位置"},
                    {"name": "成都院子精品民宿", "amenities": ["WiFi", "庭院", "茶室", "川式早餐"], "reason": "体验地道成都生活"},
                    {"name": "成都瑞吉酒店", "amenities": ["WiFi", "管家服务", "行政酒廊", "游泳池"], "reason": "春熙路商圈"},
                ],
            },
            "杭州": {
                "attractions": [
                    {"name": "西湖", "desc": "人间天堂，淡妆浓抹总相宜", "address": "西湖区龙井路1号", "ticket": 0},
                    {"name": "灵隐寺", "desc": "千年古刹，禅宗圣地", "address": "西湖区法云弄1号", "ticket": 75},
                    {"name": "宋城", "desc": "南宋文化主题公园", "address": "西湖区之江路148号", "ticket": 320},
                    {"name": "西溪湿地", "desc": "城市中的天然湿地公园", "address": "西湖区天目山路518号", "ticket": 80},
                    {"name": "雷峰塔", "desc": "西湖十景之一，白蛇传故事发生地", "address": "西湖区南山路15号", "ticket": 40},
                ],
                "breakfast_spots": ["知味观", "新丰小吃", "奎元馆", "片儿川面馆", "杭州小笼包"],
                "lunch_spots": ["楼外楼", "山外山", "外婆家", "绿茶餐厅", "杭州酒家"],
                "dinner_spots": ["河坊街小吃街", "胜利河美食街", "南宋御街", "青芝坞美食村", "龙井村农家乐"],
                "cafes": ["西湖天地星巴克", "满觉陇茶馆", "青藤茶馆", "北山路湖畔咖啡", "西溪湿地咖啡馆"],
                "addresses": ["西湖区", "上城区", "拱墅区", "滨江区", "余杭区"],
                "hotels": [
                    {"name": "杭州西湖国宾馆", "amenities": ["WiFi", "湖景房", "园林", "私人码头"], "reason": "西湖畔私家园林"},
                    {"name": "杭州法云安缦", "amenities": ["WiFi", "Spa", "禅修", "有机餐饮"], "reason": "灵隐寺旁禅意生活"},
                    {"name": "杭州西溪悦榕庄", "amenities": ["WiFi", "Spa", "湿地景观", "泳池别墅"], "reason": "西溪湿地内的静谧天堂"},
                ],
            },
            "昆明": {
                "attractions": [
                    {"name": "石林风景区", "desc": "世界自然遗产，喀斯特地貌奇观", "address": "石林彝族自治县石林大道", "ticket": 175},
                    {"name": "滇池", "desc": "云南最大的淡水湖，红嘴鸥的乐园", "address": "西山区滇池路1318号", "ticket": 0},
                    {"name": "西山森林公园", "desc": "俯瞰滇池全景，龙门石窟雄奇", "address": "西山区西山公路", "ticket": 40},
                    {"name": "翠湖公园", "desc": "昆明城中的明珠，冬季红嘴鸥聚集", "address": "五华区翠湖南路67号", "ticket": 0},
                    {"name": "云南民族村", "desc": "25个少数民族文化大观园", "address": "西山区滇池路1310号", "ticket": 90},
                    {"name": "官渡古镇", "desc": "千年古镇，老昆明文化缩影", "address": "官渡区官渡古镇", "ticket": 0},
                ],
                "breakfast_spots": ["桥香园过桥米线", "建新园", "端仕小锅米线", "英凤烧饵块", "老昆明豆花米线"],
                "lunch_spots": ["一颗印老房子", "福照楼汽锅鸡", "昆明饭店", "滇菌王", "云海肴"],
                "dinner_spots": ["南强街美食街", "祥云美食城", "园西路小吃街", "文化巷", "滇池路美食街"],
                "cafes": ["翠湖湖畔咖啡", "1903言几又", "文化巷萨尔瓦多", "文林街咖啡馆", "滇池边茶馆"],
                "addresses": ["五华区", "盘龙区", "西山区", "官渡区", "呈贡区"],
                "hotels": [
                    {"name": "昆明洲际酒店", "amenities": ["WiFi", "滇池景观", "游泳池", "Spa"], "reason": "滇池畔五星体验"},
                    {"name": "昆明花间堂民宿", "amenities": ["WiFi", "庭院", "茶室", "云南风情"], "reason": "翠湖旁老建筑改造，文艺范十足"},
                    {"name": "昆明翠湖宾馆", "amenities": ["WiFi", "湖景房", "健身房", "行政酒廊"], "reason": "翠湖公园旁，出行便利"},
                ],
            },
            "三亚": {
                "attractions": [
                    {"name": "亚龙湾", "desc": "天下第一湾，碧海蓝天白沙", "address": "吉阳区亚龙湾国家旅游度假区", "ticket": 0},
                    {"name": "天涯海角", "desc": "浪漫的爱情圣地", "address": "天涯区天涯镇", "ticket": 81},
                    {"name": "蜈支洲岛", "desc": "中国的马尔代夫，潜水胜地", "address": "海棠区蜈支洲岛", "ticket": 144},
                    {"name": "南山文化旅游区", "desc": "108米海上观音壮观庄严", "address": "崖州区南山寺", "ticket": 129},
                    {"name": "鹿回头风景区", "desc": "三亚城市全景最佳观赏点", "address": "吉阳区鹿回头路", "ticket": 42},
                ],
                "breakfast_spots": ["海南粉", "抱罗粉", "陵水酸粉", "老爸茶", "椰子鸡早餐"],
                "lunch_spots": ["第一市场海鲜", "春园海鲜广场", "友谊路海鲜", "龙泉人椰子鸡", "海亚餐厅"],
                "dinner_spots": ["大东海美食街", "解放路步行街", "商品街美食街", "三亚湾海鲜街", "海棠湾68美食街"],
                "cafes": ["大东海沙滩吧", "三亚湾日落咖啡", "后海村冲浪咖啡", "鹿回头山顶咖啡", "亚龙湾海景下午茶"],
                "addresses": ["吉阳区", "天涯区", "海棠区", "崖州区", "三亚湾"],
                "hotels": [
                    {"name": "三亚亚特兰蒂斯酒店", "amenities": ["WiFi", "水世界", "水族馆", "海景房"], "reason": "一站式度假天堂"},
                    {"name": "三亚亚龙湾万豪", "amenities": ["WiFi", "私人沙滩", "游泳池", "儿童乐园"], "reason": "亚龙湾黄金海岸线"},
                    {"name": "三亚蜈支洲岛珊瑚酒店", "amenities": ["WiFi", "海景", "潜水中心", "海鲜餐厅"], "reason": "岛上唯一酒店，独享海岛日出"},
                ],
            },
            "西安": {
                "attractions": [
                    {"name": "兵马俑", "desc": "世界第八大奇迹，秦始皇陵陪葬坑", "address": "临潼区秦陵北路", "ticket": 120},
                    {"name": "大雁塔", "desc": "唐代古塔，玄奘译经之地", "address": "雁塔区大慈恩寺内", "ticket": 50},
                    {"name": "西安城墙", "desc": "中国现存最完整的古城墙", "address": "碑林区南大街", "ticket": 54},
                    {"name": "回民街", "desc": "西安著名美食文化街区", "address": "莲湖区回民街", "ticket": 0},
                    {"name": "大唐不夜城", "desc": "盛唐文化主题步行街", "address": "雁塔区慈恩路", "ticket": 0},
                    {"name": "华清宫", "desc": "唐代皇家温泉行宫", "address": "临潼区华清路38号", "ticket": 120},
                ],
                "breakfast_spots": ["肉丸糊辣汤", "腊牛肉夹馍", "甑糕", "油茶麻花", "贾三灌汤包"],
                "lunch_spots": ["同盛祥泡馍", "德发长饺子", "西安饭庄", "春发生葫芦头", "樊记肉夹馍"],
                "dinner_spots": ["回民街美食", "永兴坊", "大唐不夜城美食街", "洒金桥", "东新街夜市"],
                "cafes": ["城墙根咖啡馆", "大雁塔旁星巴克", "钟楼书店咖啡", "大唐不夜城茶馆", "曲江书城咖啡"],
                "addresses": ["雁塔区", "碑林区", "莲湖区", "未央区", "临潼区"],
                "hotels": [
                    {"name": "西安W酒店", "amenities": ["WiFi", "曲江景观", "游泳池", "酒吧"], "reason": "曲江新区核心位置"},
                    {"name": "西安城墙内民宿", "amenities": ["WiFi", "庭院", "汉服体验", "手工早餐"], "reason": "城墙根下，体验古都韵味"},
                    {"name": "西安索菲特传奇酒店", "amenities": ["WiFi", "花园", "法式餐厅", "管家服务"], "reason": "人民广场旁历史建筑"},
                ],
            },
            "厦门": {
                "attractions": [
                    {"name": "鼓浪屿", "desc": "海上花园，钢琴之岛", "address": "思明区鼓浪屿", "ticket": 35},
                    {"name": "厦门大学", "desc": "中国最美大学之一", "address": "思明区思明南路422号", "ticket": 0},
                    {"name": "环岛路", "desc": "海景骑行路线，厦门最美道路", "address": "思明区环岛路", "ticket": 0},
                    {"name": "曾厝垵", "desc": "文艺渔村，小吃文创天堂", "address": "思明区曾厝垵", "ticket": 0},
                    {"name": "南普陀寺", "desc": "闽南佛教圣地", "address": "思明区思明南路515号", "ticket": 0},
                ],
                "breakfast_spots": ["沙茶面", "面线糊", "花生汤", "鸭肉粥", "扁食"],
                "lunch_spots": ["小眼镜大排档", "堂宴老厦门", "临家闽南菜", "乌糖沙茶面", "西门土笋冻"],
                "dinner_spots": ["中山路步行街", "第八菜市场", "沙坡尾", "SM城市广场美食区", "莲花路美食街"],
                "cafes": ["鼓浪屿张三疯奶茶", "曾厝垵海边咖啡", "沙坡尾艺术西区咖啡", "环岛路观海咖啡", "华新路老别墅咖啡"],
                "addresses": ["思明区", "湖里区", "集美区", "海沧区", "翔安区"],
                "hotels": [
                    {"name": "厦门康莱德酒店", "amenities": ["WiFi", "海景", "游泳池", "海景餐厅"], "reason": "世茂双子塔，俯瞰鼓浪屿"},
                    {"name": "鼓浪屿老别墅民宿", "amenities": ["WiFi", "花园", "钢琴", "下午茶"], "reason": "鼓浪屿上的百年别墅"},
                    {"name": "厦门W酒店", "amenities": ["WiFi", "设计感", "游泳池", "夜店风酒吧"], "reason": "宝龙一城商圈"},
                ],
            },
            "大理": {
                "attractions": [
                    {"name": "洱海", "desc": "高原明珠，风花雪月之地", "address": "大理市洱海", "ticket": 0},
                    {"name": "大理古城", "desc": "南诏国古都，文艺慢生活", "address": "大理市一塔路42号", "ticket": 0},
                    {"name": "苍山", "desc": "十九峰十八溪，云雪峰溪奇秀", "address": "大理市苍山", "ticket": 40},
                    {"name": "喜洲古镇", "desc": "白族民居建筑群，严家大院", "address": "大理市喜洲镇", "ticket": 0},
                    {"name": "双廊古镇", "desc": "洱海边最美渔村", "address": "大理市双廊镇", "ticket": 0},
                ],
                "breakfast_spots": ["喜洲粑粑", "大理米线", "烤乳扇", "稀豆粉", "巍山扒肉饵丝"],
                "lunch_spots": ["梅子井酒家", "段公子天龙八部店", "双廊渔家", "古城人民路餐厅", "尽善百年古院"],
                "dinner_spots": ["大理古城美食街", "双廊海景餐厅", "喜洲四方街", "才村码头美食", "古城洋人街"],
                "cafes": ["洱海边咖啡馆", "古城人民路咖啡馆", "双廊海景下午茶", "喜洲麦田咖啡", "苍山脚下茶馆"],
                "addresses": ["大理古城", "双廊镇", "喜洲镇", "下关镇", "才村"],
                "hotels": [
                    {"name": "大理洱海天域英迪格", "amenities": ["WiFi", "洱海景观", "游泳池", "海景餐厅"], "reason": "洱海畔国际品牌"},
                    {"name": "大理古城既下山民宿", "amenities": ["WiFi", "白族院落", "茶室", "手工早餐"], "reason": "古城核心，设计师民宿"},
                    {"name": "双廊洱海边客栈", "amenities": ["WiFi", "海景阳台", "网红打卡", "观景浴缸"], "reason": "直面洱海苍山"},
                ],
            },
            "丽江": {
                "attractions": [
                    {"name": "丽江古城", "desc": "世界文化遗产，纳西族文化中心", "address": "古城区大研古镇", "ticket": 50},
                    {"name": "玉龙雪山", "desc": "纳西族神山，北半球最南的雪山", "address": "玉龙纳西族自治县", "ticket": 130},
                    {"name": "束河古镇", "desc": "茶马古道上的宁静古镇", "address": "古城区束河古镇", "ticket": 0},
                    {"name": "泸沽湖", "desc": "高原明珠，摩梭人走婚文化", "address": "宁蒗彝族自治县泸沽湖", "ticket": 100},
                    {"name": "拉市海", "desc": "高原湿地，候鸟天堂", "address": "玉龙纳西族自治县拉市海", "ticket": 30},
                ],
                "breakfast_spots": ["丽江粑粑", "鸡豆凉粉", "腊排骨米线", "纳西烤饵块", "酥油茶"],
                "lunch_spots": ["阿婆腊排骨", "88号小吃店", "唠叨坊私房菜", "沱江鱼府", "和叔食府"],
                "dinner_spots": ["大研古城美食街", "束河四方街", "花马街美食街", "象山市场", "忠义市场夜市"],
                "cafes": ["古城观景咖啡", "束河小巴黎咖啡", "玉龙雪山下咖啡馆", "白沙古镇咖啡", "泸沽湖湖景咖啡馆"],
                "addresses": ["古城区", "束河古镇", "白沙古镇", "玉龙县", "泸沽湖"],
                "hotels": [
                    {"name": "丽江金茂璞修雪山酒店", "amenities": ["WiFi", "雪山景观", "Spa", "天文台"], "reason": "直面玉龙雪山"},
                    {"name": "丽江古城英迪格", "amenities": ["WiFi", "纳西庭院", "茶马文化", "精品餐饮"], "reason": "大研古城核心"},
                    {"name": "泸沽湖且慢湖景民宿", "amenities": ["WiFi", "湖景", "摩梭文化", "篝火晚会"], "reason": "泸沽湖畔，星空下的浪漫"},
                ],
            },
        }

        # Default data if city not in our database
        default_data = {
            "attractions": [
                {"name": f"{city}城市广场", "desc": f"{city}市中心地标广场", "address": f"{city}市中心", "ticket": 0},
                {"name": f"{city}博物馆", "desc": f"了解{ city}历史文化的好去处", "address": f"{city}文化路1号", "ticket": 30},
                {"name": f"{city}自然风景区", "desc": f"{city}周边自然风光胜地", "address": f"{city}郊区", "ticket": 80},
                {"name": f"{city}老街", "desc": f"{city}历史老街，特色小店林立", "address": f"{city}老城区", "ticket": 0},
                {"name": f"{city}寺庙/古迹", "desc": f"{city}著名文化遗址", "address": f"{city}古城区", "ticket": 25},
            ],
            "breakfast_spots": [f"{city}特色早餐店", "老字号早点铺", "当地人气早餐"],
            "lunch_spots": [f"{city}知名餐厅", "地道菜馆", "人气美食店"],
            "dinner_spots": [f"{city}美食街", "夜市小吃街", "江景餐厅"],
            "cafes": [f"市中心咖啡馆", f"文艺书店咖啡", f"河畔茶座"],
            "addresses": [f"{city}市中心", f"{city}老城区", f"{city}新区", f"{city}景区周边", f"{city}商圈"],
            "hotels": [
                {"name": f"{city}中心商务酒店", "amenities": ["WiFi", "健身房", "早餐", "会议室"], "reason": "交通便利"},
                {"name": f"{city}特色民宿", "amenities": ["WiFi", "当地风格装潢", "庭院", "家常早餐"], "reason": "体验当地生活"},
                {"name": f"{city}精品设计酒店", "amenities": ["WiFi", "设计感", "餐厅", "酒吧"], "reason": "时尚舒适"},
            ],
        }

        return data_map.get(city, default_data)

    def _build_planner_system_prompt(self) -> str:
        return """你是一个专业的旅行规划师。你的任务是根据用户的偏好和行程参数，生成一份详细、合理、个性化的旅行计划。

你必须以 JSON 格式返回结果，内容为中文。格式如下：
{
  "summary": "旅行概览",
  "day_plans": [{"day_number": 1, "activities": [{"start_time": "08:00", "end_time": "09:30", "activity_type": "TRANSPORT|SIGHTSEEING|DINING|REST|SHOPPING|HOTEL", "title": "活动名称", "description": "活动描述", "location_name": "地点名称", "address": "地址", "estimated_cost": 100.0}], "weather_note": "天气提示", "backup_plan": "备选方案"}],
  "hotel_recommendations": [{"hotel_name": "酒店名", "address": "地址", "price_per_night": 500.0, "star_rating": 4, "amenities": ["WiFi", "早餐"], "reason": "推荐理由"}],
  "transport_recommendations": [{"transport_type": "FLIGHT|TRAIN", "departure_city": "出发", "arrival_city": "到达", "departure_time": "2026-06-10T08:00:00", "arrival_time": "2026-06-10T10:30:00", "price": 800.0, "provider": "航空公司", "reason": "理由"}],
  "total_estimated_cost": 5000.0,
  "tips": ["小贴士"]
}"""

    def _build_planner_user_prompt(self, user_profile: dict, trip_params: dict, weather_data=None) -> str:
        weather_info = f"\n目的地天气预报：\n{weather_data}" if weather_data else ""
        return f"""请为以下旅行生成一份详细的旅行计划（中文输出，JSON格式）：

=== 用户偏好 ===
- 旅行风格：{user_profile.get('travel_style', '未指定')}
- 节奏偏好：{pace_label(user_profile.get('pace', 'MODERATE'))}
- 美食偏好：{food_style_label(user_profile.get('food_style', 'MIXED'))}
- 活动偏好：{', '.join(user_profile.get('activity_prefs', ['未指定']))}
- 住宿偏好：{accommodation_label(user_profile.get('accommodation', 'BNB'))}

=== 行程参数 ===
- 目的地：{trip_params.get('destination')}
- 出发城市：{trip_params.get('departure_city')}
- 日期：{trip_params.get('start_date')} 至 {trip_params.get('end_date')}
- 天数：{trip_params.get('total_days', 1)}天
- 人数：{trip_params.get('num_adults', 1)}成人 {trip_params.get('num_children', 0)}儿童
- 总预算：¥{trip_params.get('total_budget', 0)}
- 交通偏好：{trip_params.get('transport_preference')}
- 特殊要求：{trip_params.get('special_requirements', '无')}
{weather_info}

请生成完整的旅行计划。"""

    def _parse_plan_json(self, text: str) -> dict:
        text = text.strip()
        if "```json" in text:
            text = text[text.find("```json") + 7:text.find("```", text.find("```json") + 7)].strip()
        elif "```" in text:
            text = text[text.find("```") + 3:text.find("```", text.find("```") + 3)].strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"summary": "规划生成失败", "day_plans": [], "hotel_recommendations": [],
                    "transport_recommendations": [], "total_estimated_cost": 0, "tips": []}


# Helper labels
def pace_label(p: str) -> str:
    m = {"INTENSE": "特种兵式", "RELAXED": "慢节奏", "MODERATE": "适中节奏"}
    return m.get(p, p)

def food_style_label(f: str) -> str:
    m = {"STREET": "街边美食", "FINE_DINING": "高档餐厅", "MIXED": "混合体验"}
    return m.get(f, f)

def accommodation_label(a: str) -> str:
    m = {"LUXURY": "豪华酒店", "FAMILY": "家庭式住宿", "BNB": "特色民宿", "HOSTEL": "青年旅舍"}
    return m.get(a, a)

# Singleton
llm_service = LLMService()
