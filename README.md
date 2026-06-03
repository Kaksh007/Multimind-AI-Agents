# MultiMind AI

MultiMind AI is a production-oriented multi-agent research assistant. It accepts a research question, plans focused subtasks, researches them in parallel, summarizes noisy findings, and synthesizes a structured markdown report with citations.

## Features

- FastAPI backend with typed Pydantic request and response schemas
- LangGraph workflow for planner, parallel researcher, summarizer, and synthesizer stages
- Multi-provider search fallback: Tavily first, Groq Compound second, DuckDuckGo final
- Normalized source schema across providers
- Streaming Server-Sent Events progress updates
- Next.js 15 + React 19 frontend with Tailwind styling
- Markdown report rendering and source cards
- Docker support for local production-style runs

## Architecture

```text
Frontend (Next.js)
        |
        v
FastAPI Backend
        |
        v
LangGraph Workflow
        |
        +--> Planner Agent
        |
        +--> Parallel Research Agents
        |       |
        |       +--> Tavily Search
        |       +--> Groq Compound fallback
        |       +--> DuckDuckGo fallback
        |
        +--> Summarizer Agent
        |
        +--> Synthesizer Agent
        |
        v
Markdown Report + Citations
```

## Project Structure

```text
backend/
  app/
    agents/
    api/
    graph/
    models/
    prompts/
    services/search/
frontend/
  app/
  components/
  lib/
  services/
  types/
docker-compose.yml
```

## Environment Variables

Create `backend/.env`:

```env
GROQ_API_KEY=
TAVILY_API_KEY=
FRONTEND_ORIGIN=http://localhost:3000
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
```

The app is most useful with `TAVILY_API_KEY` and `GROQ_API_KEY`. Groq handles planning, summarization, and report generation. If Tavily fails or is missing, the backend tries Groq Compound, then DuckDuckGo.

## Local Setup

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## Docker

Copy the env examples first, then run:

```bash
docker compose up --build
```

Frontend: `http://localhost:3000`

Backend API: `http://localhost:8000/api`

## API

### Health

```http
GET /api/health
```

### Research

```http
POST /api/research
Content-Type: application/json

{
  "query": "Compare Pinecone vs ChromaDB for enterprise RAG systems",
  "depth": "medium"
}
```

### Streaming Research

```http
POST /api/research/stream
Content-Type: application/json

{
  "query": "Compare Pinecone vs ChromaDB for enterprise RAG systems",
  "depth": "medium"
}
```

The streaming endpoint returns Server-Sent Events where each event payload is shaped like:

```json
{
  "event": "progress",
  "message": "Researching: Pricing comparison",
  "data": null
}
```

## Interview Explanation

I designed a multi-agent orchestration workflow using LangGraph where a planner decomposes the user query into focused research tasks. Research workers execute concurrently and use a resilient provider router: Tavily is primary, Groq Compound is the intelligent fallback, and DuckDuckGo is the emergency fallback. Results are normalized into a common schema, summarized, and synthesized into a markdown report with citations while progress streams to the frontend.

## Future Improvements

- Saved reports and conversation memory
- Authentication and team workspaces
- PDF export
- PDF/webpage ingestion
- Vector database memory
- Multi-agent debate mode
- Background jobs with Redis and Celery
