from fastapi.testclient import TestClient
from api.main import app
from tracing.storage import add_span, clear_workflow
import jwt
from config.settings import settings


client = TestClient(app)


def test_create_run_endpoint():
    token = jwt.encode(
        {"sub": "test"}, settings.JWT_SECRET or "secret", algorithm="HS256"
    )
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post("/runs", json={"task": "summarize documents"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "run_id" in data


def test_streaming_sse():
    run_id = "test-run-1"
    clear_workflow(run_id)
    add_span(
        run_id, {"activity_name": "planner", "status": "ok", "workflow_id": run_id}
    )
    add_span(
        run_id, {"activity_name": "reviewer", "status": "ok", "workflow_id": run_id}
    )
    token = jwt.encode(
        {"sub": "test"}, settings.JWT_SECRET or "secret", algorithm="HS256"
    )
    headers = {"Authorization": f"Bearer {token}"}
    with client.stream("GET", f"/runs/{run_id}/stream", headers=headers) as resp:
        assert resp.status_code == 200
        lines = list(resp.iter_lines())
        payload = "".join(lines)
        assert "planner" in payload
        assert "workflow_completed" in payload
