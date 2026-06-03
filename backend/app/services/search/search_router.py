import asyncio
import logging

from app.config import get_settings
from app.models.schemas import SearchResult
from app.services.search.duckduckgo_provider import DuckDuckGoProvider
from app.services.search.groq_provider import GroqCompoundProvider
from app.services.search.tavily_provider import TavilySearchProvider

logger = logging.getLogger(__name__)


class SearchRouter:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.providers = [
            TavilySearchProvider(),
            GroqCompoundProvider(),
            DuckDuckGoProvider(),
        ]

    async def search(self, query: str, max_results: int | None = None) -> list[SearchResult]:
        limit = max_results or self.settings.search_max_results
        errors: list[str] = []

        for provider in self.providers:
            try:
                results = await asyncio.wait_for(
                    provider.search(query, max_results=limit),
                    timeout=self.settings.search_timeout_seconds + 2,
                )
                if results:
                    return results
                errors.append(f"{provider.name}: empty results")
            except Exception as exc:
                logger.warning("Search provider failed: %s", provider.name, exc_info=exc)
                errors.append(f"{provider.name}: {exc}")

        return [
            SearchResult(
                title="No external source available",
                url="https://example.com/no-results",
                content=(
                    "All configured search providers failed or returned no results. "
                    f"Provider errors: {'; '.join(errors)}"
                ),
                source="local-fallback",
            )
        ]
