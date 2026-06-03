from app.models.schemas import TaskResearch
from app.services.parser import compact_text
from app.services.search.search_router import SearchRouter


class ResearchAgent:
    def __init__(self, search_router: SearchRouter | None = None) -> None:
        self.search_router = search_router or SearchRouter()

    async def research(self, task: str) -> TaskResearch:
        sources = await self.search_router.search(task)
        findings = [compact_text(result.content, limit=360) for result in sources if result.content]
        return TaskResearch(task=task, findings=findings, sources=sources)
