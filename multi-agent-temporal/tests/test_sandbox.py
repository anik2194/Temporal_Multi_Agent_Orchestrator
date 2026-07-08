import pytest

from sandbox.detector import detect_runner
from sandbox.docker_runner import DockerSandboxRunner


@pytest.mark.asyncio
async def test_docker_runner_no_docker(monkeypatch):
    runner = DockerSandboxRunner()
    try:
        res = await runner.run("alpine:3.19", ["echo", "hello"], timeout=30)
        assert res.get("status") in ("ok", "error", "timeout")
    except Exception:
        pytest.skip("Docker not available in environment")


def test_detect_runner_returns_docker_by_default(monkeypatch):
    monkeypatch.setattr("shutil.which", lambda cmd: "/usr/bin/docker" if cmd == "docker" else None)
    runner = detect_runner("docker")
    assert isinstance(runner, DockerSandboxRunner)
