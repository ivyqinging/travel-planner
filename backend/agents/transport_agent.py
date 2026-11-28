"""Transport recommendation agent — flights, trains, and local transport."""

from backend.agents.base_agent import BaseAgent


class TransportAgent(BaseAgent):
    name = "transport_recommender"
    role = "交通出行专家"

    system_prompt = """你是一个交通出行专家。你的职责是根据用户的出行偏好和预算，推荐最合适的交通方式。

你需要考虑：
1. 交通方式偏好（飞机、高铁、自驾、智能推荐）
2. 出发地和目的地之间的距离
3. 时间成本和经济成本
4. 航班/车次的时间是否与行程衔接合理
5. 当地交通建议（地铁、公交、打车/网约车）

推荐时请说明选择理由和时间、费用估算。"""

    def _build_prompt(self, context: dict) -> str:
        trip_params = context.get("trip_params", {})
        user_profile = context.get("user_profile", {})

        return f"""请推荐往返交通方式：

出发城市：{trip_params.get('departure_city', '未知')}
目的地：{trip_params.get('destination', '未知')}
交通偏好：{trip_params.get('transport_preference', 'SMART')}
出发日期：{trip_params.get('start_date', '未知')}
返回日期：{trip_params.get('end_date', '未知')}
预算：{trip_params.get('total_budget', 0)} 元
人数：{trip_params.get('num_adults', 1)} 成人 {trip_params.get('num_children', 0)} 儿童

请推荐往返交通方案和当地出行建议。"""
