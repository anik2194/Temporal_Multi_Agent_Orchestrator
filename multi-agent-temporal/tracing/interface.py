from __future__ import annotations

from typing import Protocol, Dict, Any


class Tracer(Protocol):
    def start_span(self, workflow_id: str, activity_name: str, **meta) -> str: ...

    def end_span(
        self,
        span_id: str,
        status: str = "ok",
        output: Dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None: ...

    def emit(self, data: Dict[str, Any]) -> None: ...
