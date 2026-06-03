from typing import Any, TypedDict


class ResearchState(TypedDict, total=False):
    user_query: str
    depth: str
    tasks: list[str]
    research_results: dict[str, Any]
    summaries: list[str]
    final_report: str
    citations: list[str]
