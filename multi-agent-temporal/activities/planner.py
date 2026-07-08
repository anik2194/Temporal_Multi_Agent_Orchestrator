from __future__ import annotations

import asyncio
from typing import Any

from temporalio import activity

from tracing import get_tracer


@activity.defn(name="planner.plan")
async def plan(task: str) -> dict[str, Any]:
    tracer = get_tracer()
    workflow_id = activity.info().workflow_id
    span_id = tracer.start_span(workflow_id, "planner", input=task)
    try:
        activity.heartbeat("planning")
        await asyncio.sleep(0.05)
        plan_result = {
            "steps": [
                {
                    "name": "step1",
                    "image": "alpine:3.19",
                    "cmd": ["sh", "-c", "echo step1"],
                },
                {
                    "name": "step2",
                    "image": "alpine:3.19",
                    "cmd": ["sh", "-c", "echo step2"],
                },
            ]
        }
        tracer.end_span(span_id, status="ok", output=plan_result)
        return plan_result
    except Exception as e:
        tracer.end_span(span_id, status="error", error=str(e))
        raise
