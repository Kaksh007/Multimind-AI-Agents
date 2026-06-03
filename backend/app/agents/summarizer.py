from app.models.schemas import TaskResearch
from app.services.llm_service import LLMService


class SummarizerAgent:
    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    async def summarize(self, research: TaskResearch) -> str:
        raw = "\n".join(f"- {finding}" for finding in research.findings)
        prompt = f"Task: {research.task}\n\nRaw findings:\n{raw}\n\nReturn 3-5 concise factual bullets."
        response = await self.llm.complete(
            "You are an expert research summarizer. Remove duplicates and keep source-grounded facts.",
            prompt,
        )
        if response:
            return response.strip()
        bullets = research.findings[:5] or ["No strong source-backed finding was available."]
        return "\n".join(f"- {item}" for item in bullets)
