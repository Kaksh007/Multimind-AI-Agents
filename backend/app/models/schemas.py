from enum import Enum
from pydantic import BaseModel, Field, HttpUrl


class ResearchDepth(str, Enum):
    quick = "quick"
    medium = "medium"
    deep = "deep"


class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=800)
    depth: ResearchDepth = ResearchDepth.medium


class SearchResult(BaseModel):
    title: str
    url: str
    content: str
    source: str


class TaskResearch(BaseModel):
    task: str
    findings: list[str] = Field(default_factory=list)
    sources: list[SearchResult] = Field(default_factory=list)


class ResearchResponse(BaseModel):
    report: str
    citations: list[str]
    tasks_completed: int
    tasks: list[str]
    sources: list[SearchResult]


class StreamEvent(BaseModel):
    event: str
    message: str
    data: dict | None = None
