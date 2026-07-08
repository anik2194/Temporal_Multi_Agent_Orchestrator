from __future__ import annotations

import asyncio
from typing import Any

from temporalio import activity

from tracing import get_tracer


@activity.defn(name="reviewer.review")
async def review(results: dict[str, Any]) -> dict[str, Any]:
    tracer = get_tracer()
    workflow_id = results.get("workflow_id") or activity.info().workflow_id
    span_id = tracer.start_span(workflow_id, "reviewer", input=results)
    try:
        activity.heartbeat("reviewing")
        ok = all(r.get("status") == "ok" for r in results.get("steps", []))
        out = {
            "validated": ok,
            "summary": "All steps passed" if ok else "Some steps failed",
        }
        await asyncio.sleep(0.01)
        tracer.end_span(span_id, status="ok", output=out)
        return out
    except Exception as e:
        tracer.end_span(span_id, status="error", error=str(e))
        raise
