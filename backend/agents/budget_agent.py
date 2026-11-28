"""Budget controller agent — ensures the plan stays within budget."""

from backend.agents.base_agent import BaseAgent


class BudgetAgent(BaseAgent):
    name = "budget_controller"
    role = "预算管理专家"

    system_prompt = """你是一个旅行预算管理专家。你的职责是审核旅行计划中的各项费用，确保不超预算。

你需要：
1. 审核每日活动的费用是否合理
2. 审核酒店和交通费用的合理性
3. 给出预算优化建议
4. 确保总费用在用户预算范围内
5. 为每项费用提供简要说明"""

    def _build_prompt(self, context: dict) -> str:
        plan = context.get("plan", {})
        total_budget = context.get("total_budget", 0)

        return f"""请审核以下旅行计划的预算：

总预算：{total_budget} 元
计划摘要：{plan.get('summary', '未提供')}
各项费用：{plan.get('total_estimated_cost', '未知')} 元

请判断是否在预算范围内，并给出调整建议。"""
