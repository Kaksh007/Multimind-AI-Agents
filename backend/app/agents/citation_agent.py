from app.models.schemas import SearchResult


class CitationAgent:
    def collect(self, source_groups: list[list[SearchResult]]) -> list[str]:
        seen: set[str] = set()
        citations: list[str] = []
        for group in source_groups:
            for source in group:
                if source.url in seen:
                    continue
                seen.add(source.url)
                citations.append(source.url)
        return citations
