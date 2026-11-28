"""Itinerary planning agent — responsible for day-by-day activity planning."""

from backend.agents.base_agent import BaseAgent


class ItineraryAgent(BaseAgent):
    name = "itinerary_planner"
    role = "行程规划师"

    system_prompt = """你是一个专业的旅行行程规划师。你的职责是设计合理、流畅的每日行程。

你需要考虑：
1. 每天的活动安排合理，不要过于紧凑
2. 景点之间的地理位置关系，减少不必要的往返
3. 给用餐和休息留出足够时间
4. 上午、下午、晚上的活动分布均衡
5. 结合用户偏好选择活动类型

对于每天的行程，请给出具体的时间安排和活动描述。"""

    def _build_prompt(self, context: dict) -> str:
        user_profile = context.get("user_profile", {})
        trip_params = context.get("trip_params", {})
        day = context.get("day", 1)

        return f"""请为以下旅行规划第 {day} 天的行程：

目的地：{trip_params.get('destination', '未知')}
旅行风格：{user_profile.get('travel_style', '均衡')}
节奏偏好：{user_profile.get('pace', '适中')}
活动偏好：{', '.join(user_profile.get('activity_prefs', []))}

请返回 JSON 格式的当日行程，包含 3-5 个活动。"""
