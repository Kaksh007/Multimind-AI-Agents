# MultiMind AI

MultiMind AI is a production-oriented multi-agent research assistant that turns a user query into a structured, citation-backed markdown report. It plans research tasks, runs them in parallel, gathers sources with fallback search providers, summarizes the findings, and streams progress live to the frontend.

## One-Line Summary

Built a full-stack AI research platform with LangGraph orchestration, parallel web research, Groq-powered LLM generation, streaming UX, and a modern Next.js frontend.

## What This Project Does

- Accepts a research question from the user.
- Breaks the question into smaller research tasks with a planner agent.
- Executes multiple research tasks in parallel.
- Uses a provider fallback chain for search:
  - Tavily as the primary search provider.
  - Groq Compound as the fallback search/reasoning provider.
  - DuckDuckGo as the final fallback.
- Summarizes raw search results into concise findings.
- Synthesizes a final markdown report with citations and source links.
- Streams progress updates to the frontend while the workflow runs.

## Tech Stack

- Backend: Python 3.12, FastAPI, LangGraph, Pydantic, asyncio
- AI/LLM: Groq
- Search: Tavily, Groq Compound, DuckDuckGo fallback
- Frontend: Next.js 15, React 19, Tailwind CSS
- Deployment: Docker, docker compose

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B[FastAPI /api/research]
    B --> C[LangGraph Workflow]
    C --> D[Planner Agent]
    D --> E[Parallel Research Agents]
    E --> F[Tavily Search]
    E --> G[Groq Compound Fallback]
    E --> H[DuckDuckGo Fallback]
    E --> I[Summarizer Agent]
    I --> J[Synthesizer Agent]
    J --> K[Markdown Report + Citations]
    C --> L[Streaming Progress Events]
    L --> M[Next.js Frontend]
```

## What I Built

### Backend Orchestration

- Designed a LangGraph workflow for multi-step research.
- Implemented a planner agent that turns broad questions into focused subtasks.
- Implemented a parallel research stage to run multiple tasks concurrently.
- Added summarization and report synthesis stages.
- Added a citation collector to deduplicate and preserve source URLs.

### Search Resilience

- Built a provider abstraction layer for search.
- Added automatic fallback routing when a provider fails, times out, or returns empty results.
- Normalized all provider outputs into a common schema:

```python
{
    "title": str,
    "url": str,
    "content": str,
    "source": str
}
```

### LLM Generation

- Used Groq for all reasoning and writing tasks.
- Removed OpenAI dependency from the project.
- Kept the LLM layer modular so prompts and models can evolve independently.

### Frontend Experience

- Built a clean research workspace UI in Next.js.
- Added a research depth selector.
- Added streaming progress updates for a better sense of workflow state.
- Rendered the final report in markdown.
- Displayed source cards with titles, snippets, and outgoing links.

### Production Readiness

- Added typed request and response models.
- Added CORS configuration for frontend/backend integration.
- Added Docker and docker compose support.
- Added environment variable examples.
- Added modular project structure for easier maintenance.

## API Surface

### `GET /api/health`

Returns a simple service health check.

### `POST /api/research`

Runs the complete workflow and returns the final report.

Example request:

```json
{
  "query": "Compare Pinecone vs ChromaDB for enterprise RAG systems",
  "depth": "medium"
}
```

### `POST /api/research/stream`

Streams progress events to the frontend while the research workflow runs.

## Notable Implementation Details

- Planner, summarizer, and synthesizer all use Groq-backed generation.
- Search is isolated behind a router so the downstream agents stay provider-agnostic.
- The research stage is concurrent, which keeps the system responsive on multi-part queries.
- The frontend is connected through a streaming API, so the user sees live execution updates rather than waiting in silence.
- The final output is a structured markdown report, which makes it easy to reuse on a portfolio site, in a document, or in a demo.

## Resume-Ready Bullets

- Built a full-stack multi-agent research assistant using FastAPI, LangGraph, and Next.js with live streaming progress updates.
- Designed a parallel research workflow with planner, researcher, summarizer, and synthesizer agents for structured report generation.
- Implemented a multi-provider search fallback system with Tavily, Groq Compound, and DuckDuckGo to improve reliability and uptime.
- Used Groq for all LLM reasoning, writing, and synthesis tasks while keeping the system modular and production-oriented.
- Shipped a polished frontend that renders markdown reports, citations, and source cards in a clean research workspace UI.

## Portfolio Summary

MultiMind AI demonstrates agent orchestration, workflow engineering, search resilience, and user-facing product design in one project. It shows that the system can take a natural-language research prompt, decompose it into tasks, research in parallel, synthesize a coherent answer, and present the result in a polished UI with citations.

## Example Use Case

Query:

```text
Compare Pinecone vs ChromaDB for enterprise RAG systems
```

Output includes:

- Overview
- Feature comparison
- Pricing comparison
- Scalability analysis
- Pros and cons
- Recommendation
- Citations and source links

## Current Status

- Backend API implemented and validated.
- Streaming workflow implemented.
- Frontend research workspace implemented.
- Docker support added.
- Groq is the LLM provider for generation.

## Future Enhancements

- Saved reports
- User authentication
- PDF export
- Conversation memory
- Team collaboration
- PDF ingestion
- Vector database memory
- Debate mode between agents

