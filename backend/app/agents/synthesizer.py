from app.models.schemas import SearchResult
from app.services.llm_service import LLMService
from app.services.parser import domain_from_url


class SynthesizerAgent:
    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    async def synthesize(self, query: str, summaries: list[str], citations: list[str], sources: list[SearchResult]) -> str:
        source_lines = "\n".join(f"- {source.title} ({source.url})" for source in sources[:12])
        prompt = (
            f"User query: {query}\n\n"
            f"Summaries:\n{chr(10).join(summaries)}\n\n"
            f"Sources:\n{source_lines}\n\n"
            "Create a markdown report with overview, comparison, pricing if relevant, "
            "scalability/risks, pros and cons, recommendation, and citations."
        )
        response = await self.llm.complete(
            "You are a senior research analyst. Produce source-grounded markdown with clear citations.",
            prompt,
        )
        if response:
            return response.strip()

        citation_block = "\n".join(f"- [{domain_from_url(url)}]({url})" for url in citations)
        return (
            f"# Research Report: {query}\n\n"
            "## Overview\n"
            "This report was generated from parallel research tasks and normalized source results.\n\n"
            "## Key Findings\n"
            + "\n\n".join(summaries)
            + "\n\n## Recommendation\n"
            "Use the findings above to choose the option that best matches your constraints, budget, "
            "operational maturity, and scalability requirements.\n\n"
            "## Citations\n"
            f"{citation_block or '- No citations available'}"
        )
