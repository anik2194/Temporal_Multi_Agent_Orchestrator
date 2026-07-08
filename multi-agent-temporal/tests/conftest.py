import pytest
from api.main import app


class DummyClient:
    async def start_workflow(self, *args, **kwargs):
        return None


@pytest.fixture(autouse=True)
def mock_temporal_connect(monkeypatch):
    async def fake_connect(*args, **kwargs):
        return DummyClient()

    try:
        import temporalio.client

        monkeypatch.setattr(temporalio.client.Client, "connect", fake_connect)
    except ImportError:
        pass

    app.state.client = DummyClient()
