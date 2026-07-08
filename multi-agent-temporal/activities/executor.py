from __future__ import annotations

from typing import Any

from temporalio import activity

from config.settings import settings
from sandbox.detector import detect_runner
from tracing import get_tracer


@activity.defn(name="executor.execute")
async def execute(step: dict[str, Any]) -> dict[str, Any]:
    tracer = get_tracer()
    workflow_id = step.get("workflow_id") or activity.info().workflow_id
    step_name = step.get("name", "unknown")
    span_id = tracer.start_span(workflow_id, f"executor:{step_name}", input=step)
    runner = detect_runner(settings.SANDBOX_RUNTIME)
    timeout = int(step.get("timeout", settings.EXECUTOR_TIMEOUT))

    try:
        activity.heartbeat(f"executing:{step_name}")
        result = await runner.run(
            step["image"],
            step["cmd"],
            timeout=timeout,
            input_data=step.get("input"),
        )
        status = "ok" if result.get("status") == "ok" else "error"
        tracer.end_span(span_id, status=status, output=result)
        return {"status": status, "result": result}
    except Exception as e:
        tracer.end_span(span_id, status="error", error=str(e))
        raise
