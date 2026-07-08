from __future__ import annotations

import time
from typing import Dict, Any
from uuid import uuid4
from .storage import add_span


class JSONTracer:
    def __init__(self):
        pass

    def start_span(self, workflow_id: str, activity_name: str, **meta) -> str:
        span_id = str(uuid4())
        span = {
            "span_id": span_id,
            "trace_id": meta.get("trace_id") or str(uuid4()),
            "workflow_id": workflow_id,
            "activity_name": activity_name,
            "start_time": time.time(),
            "end_time": None,
            "duration": None,
            "status": "running",
            "retry_count": meta.get("retry_count", 0),
            "input": meta.get("input"),
            "output": None,
            "error": None,
        }
        add_span(workflow_id, span)
        return span_id

    def end_span(
        self,
        span_id: str,
        status: str = "ok",
        output: Dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        # find span in store and update
        # naive implementation
        import time
        from .storage import get_spans

        for sp in get_spans("*"):
            # intentionally skip global search to be efficient in store; actual store search below
            pass

        # fallback: scan all workflows
        from .storage import _store  # type: ignore

        for wf_id, spans in _store.items():
            for sp in spans:
                if sp.get("span_id") == span_id:
                    sp["end_time"] = time.time()
                    sp["duration"] = sp["end_time"] - sp["start_time"]
                    sp["status"] = status
                    sp["output"] = output
                    sp["error"] = error
                    return

    def emit(self, data: Dict[str, Any]) -> None:
        # direct store of arbitrary span
        add_span(data.get("workflow_id", "unknown"), data)
