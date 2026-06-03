import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.graph.workflow import ResearchWorkflow
from app.models.schemas import ResearchRequest, ResearchResponse

router = APIRouter()
workflow = ResearchWorkflow()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest) -> ResearchResponse:
    return await workflow.run(request.query, request.depth)


@router.post("/research/stream")
async def research_stream(request: ResearchRequest) -> StreamingResponse:
    async def event_stream():
        async for event in workflow.stream(request.query, request.depth):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
