from __future__ import annotations

import asyncio
import json
import logging
import os
import subprocess
from dataclasses import dataclass, field
from typing import Any

from .interface import SandboxResult

logger = logging.getLogger(__name__)


@dataclass
class ContainerSandboxRunner:
    """Run untrusted code in an isolated container with no host network access."""

    runtime: str | None = None
    memory: str = field(default_factory=lambda: os.getenv("SANDBOX_MEMORY", "256m"))
    cpus: str = field(default_factory=lambda: os.getenv("SANDBOX_CPUS", "0.5"))
    user: str = field(default_factory=lambda: os.getenv("SANDBOX_USER", "1000:1000"))
    extra_args: str = field(default_factory=lambda: os.getenv("SANDBOX_EXTRA_ARGS", ""))
    tmpfs_size: str = field(default_factory=lambda: os.getenv("SANDBOX_TMPFS", "64m"))

    def build_command(self, image: str, command: list[str]) -> list[str]:
        docker_cmd = [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--read-only",
            "--tmpfs",
            f"/tmp:rw,noexec,nosuid,size={self.tmpfs_size}",
            "--user",
            self.user,
            "--memory",
            self.memory,
            "--cpus",
            self.cpus,
            "--pids-limit",
            "64",
            "--security-opt",
            "no-new-privileges",
            "--cap-drop",
            "ALL",
        ]
        if self.runtime:
            docker_cmd += ["--runtime", self.runtime]
        if self.extra_args:
            docker_cmd += self.extra_args.split()
        docker_cmd += [image] + command
        return docker_cmd

    async def run(
        self,
        image: str,
        command: list[str],
        timeout: int,
        input_data: dict[str, Any] | None = None,
    ) -> SandboxResult:
        docker_cmd = self.build_command(image, command)
        logger.info("sandbox_run", runtime=self.runtime or "default", image=image)

        try:

            def _run() -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    docker_cmd,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )

            proc = await asyncio.to_thread(_run)
            stdout = proc.stdout
            stderr = proc.stderr
            exit_code = proc.returncode

            try:
                parsed: Any = json.loads(stdout)
            except Exception:
                parsed = {"stdout": stdout, "stderr": stderr}

            return SandboxResult(
                {
                    "status": "ok" if exit_code == 0 else "error",
                    "exit_code": exit_code,
                    "output": parsed,
                    "raw_stdout": stdout,
                    "raw_stderr": stderr,
                    "runtime": self.runtime or "runc",
                }
            )
        except subprocess.TimeoutExpired:
            logger.exception("sandbox timeout")
            return SandboxResult({"status": "timeout", "error": "timeout"})
        except FileNotFoundError:
            logger.exception("docker CLI not found")
            return SandboxResult({"status": "error", "error": "docker CLI not found"})
        except Exception as e:
            logger.exception("sandbox run failed")
            return SandboxResult({"status": "error", "error": str(e)})
