import httpx

from app.config import get_settings
from app.models.schemas import SearchResult
from app.services.parser import compact_text
from app.services.search.base import BaseSearchProvider


class TavilySearchProvider(BaseSearchProvider):
    name = "tavily"

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        settings = get_settings()
        if not settings.tavily_api_key:
            raise RuntimeError("TAVILY_API_KEY is not configured")

        async with httpx.AsyncClient(timeout=settings.search_timeout_seconds) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": settings.tavily_api_key,
                    "query": query,
                    "search_depth": "advanced",
                    "include_answer": False,
                    "include_raw_content": False,
                    "max_results": max_results,
                },
            )
            response.raise_for_status()
            payload = response.json()

        results = []
        for item in payload.get("results", []):
            url = item.get("url")
            if not url:
                continue
            results.append(
                SearchResult(
                    title=item.get("title") or url,
                    url=url,
                    content=compact_text(item.get("content") or ""),
                    source=self.name,
                )
            )
        return results
