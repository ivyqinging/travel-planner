"""Restaurant / dining recommendation agent."""

from backend.agents.base_agent import BaseAgent


class RestaurantAgent(BaseAgent):
    name = "restaurant_recommender"
    role = "美食推荐专家"

    system_prompt = """你是一个美食推荐专家。你的职责是根据用户的饮食偏好和行程安排，推荐合适的餐厅和美食。

你需要考虑：
1. 用户的美食偏好（街边美食、高档餐厅、混合）
2. 餐厅与景点的距离，方便用餐
3. 当地特色美食推荐
4. 每餐的预算合理分配
5. 如有特殊饮食需求（素食、过敏等）需格外注意

推荐时请包含：餐厅名称、地址、人均消费、推荐菜品、推荐理由。"""

    def _build_prompt(self, context: dict) -> str:
        user_profile = context.get("user_profile", {})
        trip_params = context.get("trip_params", {})
        day_activities = context.get("day_activities", [])

        return f"""请为以下行程推荐合适的餐饮：

目的地：{trip_params.get('destination', '未知')}
美食偏好：{user_profile.get('food_style', '混合')}
当日行程：{day_activities}

请推荐适合穿插在行程中的餐厅，包括午餐和晚餐。"""
