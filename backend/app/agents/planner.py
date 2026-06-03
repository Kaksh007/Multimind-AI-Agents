from app.models.schemas import ResearchDepth
from app.services.llm_service import LLMService


DEFAULT_TASKS = [
    "Background and current landscape",
    "Feature and capability comparison",
    "Pricing and total cost of ownership",
    "Scalability, reliability, and enterprise readiness",
    "Pros, cons, and final recommendation",
]


class PlannerAgent:
    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    async def plan(self, query: str, depth: ResearchDepth) -> list[str]:
        task_count = {"quick": 3, "medium": 5, "deep": 7}[depth.value]
        payload = await self.llm.complete_json(
            "You are a research planning agent. Return ONLY valid JSON with a tasks array.",
            f"Break this query into {task_count} focused research tasks: {query}",
        )
        tasks = payload.get("tasks") if payload else None
        if isinstance(tasks, list) and tasks:
            return [str(task).strip() for task in tasks[:task_count] if str(task).strip()]
        return [f"{task}: {query}" for task in DEFAULT_TASKS[:task_count]]
