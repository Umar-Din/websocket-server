import pytest
from fastapi.testclient import TestClient
from main import app as fastapi_app
from unittest.mock import AsyncMock, patch

@pytest.fixture(scope="session")
def app():
    return fastapi_app

@pytest.fixture
def client():
    return TestClient(fastapi_app)

@pytest.fixture
async def async_redis_mock(monkeypatch):
    import redis_manager.redis_client as redis_client
    mock_redis = AsyncMock()
    monkeypatch.setattr(redis_client, "REDIS", mock_redis)
    return mock_redis

@pytest.fixture
def patch_requests_post(monkeypatch):
    from auth import auth_service
    monkeypatch.setattr(auth_service, "requests", AsyncMock())
    return auth_service.requests

