from abc import ABC, abstractmethod

from app.models.schemas import SearchResult


class BaseSearchProvider(ABC):
    name: str

    @abstractmethod
    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        raise NotImplementedError
