from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable

from langgraph.graph import END, START, StateGraph

from app.agents.citation_agent import CitationAgent
from app.agents.planner import PlannerAgent
from app.agents.researcher import ResearchAgent
from app.agents.summarizer import SummarizerAgent
from app.agents.synthesizer import SynthesizerAgent
from app.config import get_settings
from app.graph.state import ResearchState
from app.models.schemas import ResearchDepth, ResearchResponse, SearchResult, TaskResearch

ProgressCallback = Callable[[str, dict | None], None]


class ResearchWorkflow:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.planner = PlannerAgent()
        self.researcher = ResearchAgent()
        self.summarizer = SummarizerAgent()
        self.synthesizer = SynthesizerAgent()
        self.citations = CitationAgent()
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(ResearchState)
        graph.add_node("planner", self._planner_node)
        graph.add_node("research", self._research_node)
        graph.add_node("summarizer", self._summarizer_node)
        graph.add_node("synthesizer", self._synthesizer_node)
        graph.add_edge(START, "planner")
        graph.add_edge("planner", "research")
        graph.add_edge("research", "summarizer")
        graph.add_edge("summarizer", "synthesizer")
        graph.add_edge("synthesizer", END)
        return graph.compile()

    async def run(self, query: str, depth: ResearchDepth) -> ResearchResponse:
        state = await self.graph.ainvoke({"user_query": query, "depth": depth.value})
        return self._response_from_state(state)

    async def stream(self, query: str, depth: ResearchDepth) -> AsyncIterator[dict]:
        progress_queue: asyncio.Queue[dict] = asyncio.Queue()

        def emit(message: str, data: dict | None = None) -> None:
            progress_queue.put_nowait({"event": "progress", "message": message, "data": data})

        async def run_workflow() -> ResearchResponse:
            return await self._run_manual(query, depth, emit)

        task = asyncio.create_task(run_workflow())
        while not task.done() or not progress_queue.empty():
            try:
                yield await asyncio.wait_for(progress_queue.get(), timeout=0.2)
            except TimeoutError:
                continue

        response = await task
        yield {"event": "complete", "message": "Research complete", "data": response.model_dump(mode="json")}

    async def _run_manual(self, query: str, depth: ResearchDepth, emit: ProgressCallback) -> ResearchResponse:
        emit("Planning research tasks...")
        tasks = await self.planner.plan(query, depth)
        emit("Research plan created", {"tasks": tasks})

        semaphore = asyncio.Semaphore(self.settings.research_concurrency)

        async def research_task(task: str) -> TaskResearch:
            async with semaphore:
                emit(f"Researching: {task}")
                return await self.researcher.research(task)

        research_results = await asyncio.gather(*(research_task(task) for task in tasks))

        summaries = []
        for result in research_results:
            emit(f"Summarizing: {result.task}")
            summaries.append(await self.summarizer.summarize(result))

        source_groups = [result.sources for result in research_results]
        citations = self.citations.collect(source_groups)
        sources = [source for group in source_groups for source in group]
        emit("Generating final report...")
        report = await self.synthesizer.synthesize(query, summaries, citations, sources)
        return ResearchResponse(
            report=report,
            citations=citations,
            tasks_completed=len(tasks),
            tasks=tasks,
            sources=sources,
        )

    async def _planner_node(self, state: ResearchState) -> ResearchState:
        depth = ResearchDepth(state.get("depth", ResearchDepth.medium.value))
        tasks = await self.planner.plan(state["user_query"], depth)
        return {"tasks": tasks}

    async def _research_node(self, state: ResearchState) -> ResearchState:
        results = await asyncio.gather(*(self.researcher.research(task) for task in state["tasks"]))
        return {"research_results": {item.task: item.model_dump() for item in results}}

    async def _summarizer_node(self, state: ResearchState) -> ResearchState:
        researches = [TaskResearch(**item) for item in state["research_results"].values()]
        summaries = await asyncio.gather(*(self.summarizer.summarize(item) for item in researches))
        return {"summaries": summaries}

    async def _synthesizer_node(self, state: ResearchState) -> ResearchState:
        researches = [TaskResearch(**item) for item in state["research_results"].values()]
        source_groups = [item.sources for item in researches]
        citations = self.citations.collect(source_groups)
        sources = [source for group in source_groups for source in group]
        report = await self.synthesizer.synthesize(state["user_query"], state["summaries"], citations, sources)
        return {"final_report": report, "citations": citations}

    def _response_from_state(self, state: ResearchState) -> ResearchResponse:
        researches = [TaskResearch(**item) for item in state.get("research_results", {}).values()]
        sources: list[SearchResult] = [source for research in researches for source in research.sources]
        return ResearchResponse(
            report=state["final_report"],
            citations=state.get("citations", []),
            tasks_completed=len(state.get("tasks", [])),
            tasks=state.get("tasks", []),
            sources=sources,
        )
