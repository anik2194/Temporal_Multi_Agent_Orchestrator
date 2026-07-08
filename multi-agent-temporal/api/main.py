from __future__ import annotations

import asyncio
import json
from typing import Optional

import jwt
import structlog
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from uuid import uuid4

from config.settings import settings
from models.schemas import RunRequest, RunStatus
from tracing.storage import get_spans
from utils.logging_config import configure_logging
from workflow.orchestrator import MultiAgentWorkflow

app = FastAPI(title="Multi-Agent Temporal Orchestrator")
logger = structlog.get_logger()


@app.on_event("startup")
async def startup_event():
    configure_logging()
    from temporalio.client import Client

    app.state.client = await Client.connect(
        f"{settings.TEMPORAL_HOST}:{settings.TEMPORAL_PORT}"
    )


def verify_jwt(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    try:
        token = authorization.split(" ")[1]
        if not settings.JWT_SECRET:
            return
        jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/healthz")
async def healthz():
    return JSONResponse(content={"status": "ok"})


@app.get("/readyz")
async def readyz():
    return JSONResponse(content={"status": "ready"})


@app.post("/runs")
async def create_run(req: RunRequest, auth=Depends(verify_jwt)):
    run_id = str(uuid4())
    logger.info("starting_workflow", run_id=run_id, task=req.task)
    try:
        await app.state.client.start_workflow(
            MultiAgentWorkflow.run,
            req.task,
            id=run_id,
            task_queue=settings.TASK_QUEUE,
        )
    except Exception as e:
        logger.error("workflow_start_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
    return JSONResponse(content={"run_id": run_id})


@app.get("/runs/{run_id}")
async def get_run(run_id: str, auth=Depends(verify_jwt)):
    spans = get_spans(run_id)
    status = "running"
    result = None
    for span in spans:
        if span.get("activity_name") == "reviewer" and span.get("status") == "ok":
            status = "completed"
            result = span.get("output")
        elif span.get("status") == "error":
            status = "failed"
    return RunStatus(run_id=run_id, status=status, result=result)


def sse_event(event: str, data: dict) -> str:
    payload = json.dumps({"event": event, "data": data})
    return f"data: {payload}\n\n"


@app.get("/runs/{run_id}/stream")
async def stream_run(request: Request, run_id: str, auth=Depends(verify_jwt)):
    async def event_generator():
        last_seen = 0
        yield sse_event("workflow_started", {"workflow_id": run_id})
        while True:
            if await request.is_disconnected():
                break
            spans = get_spans(run_id)
            if len(spans) > last_seen:
                for span in spans[last_seen:]:
                    name = span.get("activity_name", "")
                    event_name = "workflow_event"
                    if "planner" in name:
                        event_name = (
                            "planner_completed"
                            if span.get("status") != "running"
                            else "planner_started"
                        )
                    elif "executor" in name:
                        event_name = (
                            "executor_completed"
                            if span.get("status") != "running"
                            else "executor_started"
                        )
                    elif "reviewer" in name:
                        event_name = (
                            "reviewer_completed"
                            if span.get("status") != "running"
                            else "reviewer_started"
                        )
                    yield sse_event(event_name, span)
                last_seen = len(spans)
                if any(
                    s.get("activity_name") == "reviewer" and s.get("status") == "ok"
                    for s in spans
                ):
                    yield sse_event("workflow_completed", {"workflow_id": run_id})
                    break
            await asyncio.sleep(0.5)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
