from __future__ import annotations

import logging
import shutil
import subprocess

from .base import ContainerSandboxRunner

logger = logging.getLogger(__name__)

GVISOR_RUNTIME = "runsc"


def is_gvisor_available() -> bool:
    """Return True when Docker can launch containers with the gVisor runsc runtime."""
    if not shutil.which("docker"):
        return False
    try:
        proc = subprocess.run(
            ["docker", "info", "--format", "{{json .Runtimes}}"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0:
            return False
        return GVISOR_RUNTIME in proc.stdout
    except Exception:
        return False


class GvisorSandboxRunner(ContainerSandboxRunner):
    """Execute untrusted steps inside a gVisor-sandboxed container (runsc runtime)."""

    def __init__(self) -> None:
        if not is_gvisor_available():
            raise RuntimeError(
                "gVisor (runsc) runtime is not available. "
                "Install gVisor and configure Docker: https://gvisor.dev/docs/user_guide/install/"
            )
        super().__init__(runtime=GVISOR_RUNTIME)
