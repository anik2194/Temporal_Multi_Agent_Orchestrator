from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel


class RunRequest(BaseModel):
    task: str


class RunResponse(BaseModel):
    run_id: str


class RunStatus(BaseModel):
    run_id: str
    status: str
    result: Optional[Any] = None
