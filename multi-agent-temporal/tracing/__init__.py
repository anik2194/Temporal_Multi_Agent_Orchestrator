from __future__ import annotations

from typing import Dict, Any
import time
import json
from uuid import uuid4
from . import storage


class Tracer:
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
        storage.add_span(workflow_id, span)
        return span_id

    def end_span(
        self,
        span_id: str,
        status: str = "ok",
        output: Dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        # find span and update by rewriting file (simple approach)
        # read existing spans
        # scan files to find the span and update it
        # find the span by scanning all workflow files
        # We will search every workflow file under TRACE_DIR
        from .storage import TRACE_DIR

        for path in TRACE_DIR.glob("*.ndjson"):
            wf = path.stem
            wf = wf.replace("_", "/")
            lines = []
            updated = False
            with path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    try:
                        obj = json.loads(line)
                    except Exception:
                        obj = None
                    if obj and obj.get("span_id") == span_id:
                        obj["end_time"] = time.time()
                        obj["duration"] = (
                            obj["end_time"] - obj.get("start_time", obj["end_time"])
                            if obj.get("start_time")
                            else None
                        )
                        obj["status"] = status
                        obj["output"] = output
                        obj["error"] = error
                        updated = True
                    lines.append(obj)
            if updated:
                # rewrite file
                with path.open("w", encoding="utf-8") as fh:
                    for obj in lines:
                        if obj is None:
                            continue
                        fh.write(json.dumps(obj, default=str) + "\n")
                return

    def emit(self, data: Dict[str, Any]) -> None:
        storage.add_span(data.get("workflow_id", "unknown"), data)


def get_tracer() -> Tracer:
    return Tracer()
