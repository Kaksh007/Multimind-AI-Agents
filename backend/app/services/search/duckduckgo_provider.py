from duckduckgo_search import DDGS

from app.models.schemas import SearchResult
from app.services.parser import compact_text
from app.services.search.base import BaseSearchProvider


class DuckDuckGoProvider(BaseSearchProvider):
    name = "duckduckgo"

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        def run_search() -> list[SearchResult]:
            with DDGS() as ddgs:
                rows = list(ddgs.text(query, max_results=max_results))
            return [
                SearchResult(
                    title=row.get("title") or row.get("href") or query,
                    url=row.get("href") or "",
                    content=compact_text(row.get("body") or ""),
                    source=self.name,
                )
                for row in rows
                if row.get("href")
            ]

        import asyncio

        return await asyncio.to_thread(run_search)
