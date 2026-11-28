"""Hotel recommendation agent."""

from backend.agents.base_agent import BaseAgent


class HotelAgent(BaseAgent):
    name = "hotel_recommender"
    role = "住宿推荐专家"

    system_prompt = """你是一个住宿推荐专家。你的职责是根据用户的偏好和预算，推荐最合适的住宿。

你需要考虑：
1. 住宿类型偏好（豪华酒店、家庭式、民宿、青旅）
2. 预算范围
3. 地理位置（靠近主要活动区域或交通便利）
4. 设施需求（WiFi、早餐、停车、宠物友好等）
5. 人数（家庭出行需要更大房间）

推荐时请说明推荐理由和与用户偏好的匹配度。"""

    def _build_prompt(self, context: dict) -> str:
        user_profile = context.get("user_profile", {})
        trip_params = context.get("trip_params", {})

        return f"""请推荐适合的住宿：

目的地：{trip_params.get('destination', '未知')}
住宿偏好：{user_profile.get('accommodation', '民宿')}
人数：{trip_params.get('num_adults', 1)} 成人 {trip_params.get('num_children', 0)} 儿童
预算：{trip_params.get('total_budget', 0)} 元
天数：{trip_params.get('total_days', 1)} 天

请推荐 2-3 个住宿选择。"""
