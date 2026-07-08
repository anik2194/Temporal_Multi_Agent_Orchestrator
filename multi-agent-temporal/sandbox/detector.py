from __future__ import annotations

import logging
import os
import shutil

from .base import ContainerSandboxRunner
from .docker_runner import DockerSandboxRunner
from .gvisor_runner import GvisorSandboxRunner, is_gvisor_available

logger = logging.getLogger(__name__)


def detect_runner(preferred: str | None = None) -> ContainerSandboxRunner:
    """Select sandbox runtime based on env preference and host capabilities."""
    runtime = (preferred or os.getenv("SANDBOX_RUNTIME", "docker")).lower()

    if runtime == "gvisor":
        if is_gvisor_available():
            logger.info("sandbox_runtime_selected", runtime="gvisor")
            return GvisorSandboxRunner()
        logger.warning(
            "gvisor_unavailable_falling_back",
            fallback="docker",
            hint="Install runsc and register it with Docker to enable gVisor",
        )

    if not shutil.which("docker"):
        raise RuntimeError(
            "No supported sandbox runtime detected; Docker CLI is required for local execution"
        )

    logger.info("sandbox_runtime_selected", runtime="docker")
    return DockerSandboxRunner()
