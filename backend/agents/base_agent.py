"""Base agent class for the multi-agent planning system."""

from backend.services.llm_service import llm_service


class BaseAgent:
    """Base class for all planning agents."""

    name: str = "base"
    role: str = "通用助手"
    system_prompt: str = "你是一个旅行规划助手。"

    async def think(self, context: dict) -> str:
        """Send a prompt to the LLM and get a response."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": self._build_prompt(context)},
        ]
        return await llm_service.chat(messages, temperature=0.7)

    def _build_prompt(self, context: dict) -> str:
        """Build the user prompt from context. Override in subclasses."""
        return str(context)

    def to_dict(self) -> dict:
        return {"name": self.name, "role": self.role}
