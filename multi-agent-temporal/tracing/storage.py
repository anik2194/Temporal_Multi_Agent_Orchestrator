"""Trace storage with pluggable backends.

This module exposes a simple API used by the API server and tests:
- add_span(workflow_id, span)
- get_spans(workflow_id) -> list[span]
- clear_workflow(workflow_id)

By default it writes newline-delimited JSON files to `./traces/`.
In production this can be replaced with a Langfuse backend.
"""

from __future__ import annotations

import json
import os
from typing import Dict, Any, List
from pathlib import Path

TRACE_DIR = Path(os.getenv("TRACE_DIR", "./traces"))
TRACE_DIR.mkdir(parents=True, exist_ok=True)


def _path_for_workflow(workflow_id: str) -> Path:
    safe = workflow_id.replace("/", "_")
    return TRACE_DIR / f"{safe}.ndjson"


def add_span(workflow_id: str, span: Dict[str, Any]) -> None:
    path = _path_for_workflow(workflow_id)
    # append JSON line
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(span, default=str) + "\n")


def get_spans(workflow_id: str) -> List[Dict[str, Any]]:
    path = _path_for_workflow(workflow_id)
    if not path.exists():
        return []
    out: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                # skip malformed lines
                continue
    return out


def clear_workflow(workflow_id: str) -> None:
    path = _path_for_workflow(workflow_id)
    try:
        path.unlink()
    except FileNotFoundError:
        pass
