from __future__ import annotations

from typing import Protocol, Dict, Any


class SandboxResult(dict):
    pass


class SandboxRunner(Protocol):
    async def run(
        self,
        image: str,
        command: list[str],
        timeout: int,
        input_data: Dict[str, Any] | None = None,
    ) -> SandboxResult: ...
