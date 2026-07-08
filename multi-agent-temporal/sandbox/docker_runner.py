from __future__ import annotations

from .base import ContainerSandboxRunner


class DockerSandboxRunner(ContainerSandboxRunner):
    """Hardened container sandbox using the default Docker runtime (runc)."""

    def __init__(self) -> None:
        super().__init__(runtime=None)
