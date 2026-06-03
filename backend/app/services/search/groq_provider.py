import httpx

from app.config import get_settings
from app.models.schemas import SearchResult
from app.services.parser import compact_text
from app.services.search.base import BaseSearchProvider


class GroqCompoundProvider(BaseSearchProvider):
    name = "groq-compound"

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        settings = get_settings()
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")

        async with httpx.AsyncClient(timeout=settings.search_timeout_seconds) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json={
                    "model": "compound-beta",
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are a web research provider. Return concise factual findings "
                                "with source URLs. Avoid speculation."
                            ),
                        },
                        {"role": "user", "content": query},
                    ],
                    "temperature": 0.1,
                },
            )
            response.raise_for_status()
            payload = response.json()

        message = payload["choices"][0]["message"]
        content = message.get("content", "")
        citations = []
        for item in message.get("executed_tools", []) or []:
            if isinstance(item, dict):
                citations.extend(item.get("search_results", []) or [])

        results: list[SearchResult] = []
        for citation in citations[:max_results]:
            url = citation.get("url")
            if not url:
                continue
            results.append(
                SearchResult(
                    title=citation.get("title") or url,
                    url=url,
                    content=compact_text(citation.get("content") or content),
                    source=self.name,
                )
            )

        if not results and content:
            results.append(
                SearchResult(
                    title=f"Groq Compound research for {query}",
                    url="https://groq.com/",
                    content=compact_text(content),
                    source=self.name,
                )
            )
        return results
