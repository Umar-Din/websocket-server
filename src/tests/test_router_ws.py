import pytest
from unittest.mock import patch
from starlette.testclient import TestClient
from datetime import datetime, timezone
from main import app
from auth.token_schema import TokenData
from web_socket.connection_manager import Connection

client = TestClient(app)


# ----------------------------
# Existing WebSocket tests
# ----------------------------
@pytest.mark.asyncio
@patch("ws_channels.router.validate_token")
async def test_websocket_connect_success(mock_validate_token):
    mock_validate_token.return_value = TokenData(user_id=1)

    with TestClient(app).websocket_connect(
        "/ws/test",
        headers={"Authorization": "fake-token"}
    ) as websocket:
        # First message = connected event
        data = websocket.receive_text()
        assert data == '{"type":"connected","channel":"test"}'

        # Now test ping-pong
        websocket.send_text("ping")
        data = websocket.receive_text()
        assert data == "pong"


@pytest.mark.asyncio
@patch("ws_channels.router.validate_token")
async def test_websocket_connect_invalid_token(mock_validate_token):
    from custom_exceptions.exceptions import InvalidJwtToken
    mock_validate_token.side_effect = InvalidJwtToken("bad token")

    with TestClient(app).websocket_connect(
        "/ws/test",
        headers={"Authorization": "bad-token"}
    ) as websocket:
        data = websocket.receive_text()
        assert "Authentication required" in data or "bad token" in data


# ----------------------------
# New /ws/connections tests
# ----------------------------
@pytest.fixture
def mock_manager(monkeypatch):
    """Mock the connection manager with sample data."""

    class MockManager:
        def get_connection_details(self):
            now = datetime.now(timezone.utc)
            return {
                "forecast": [
                    Connection(websocket=None, channel="forecast", user_id=1),
                ]
            }

    monkeypatch.setattr("ws_channels.router.manager", MockManager())
    return MockManager()


def test_get_connection_details_auth_required(mock_manager, monkeypatch):
    """Should return 401 if service token is invalid."""
    monkeypatch.setattr("ws_channels.router.verify_service_token", lambda token: False)

    response = client.get("/ws/connections?service_token=invalid")
    assert response.status_code == 401
    assert "Authentication Required" in response.text


def test_get_connection_details_success(mock_manager, monkeypatch):
    """Should return HTML table with user/channel info when token is valid."""
    monkeypatch.setattr("ws_channels.router.verify_service_token", lambda token: True)

    response = client.get("/ws/connections?service_token=valid")
    assert response.status_code == 200
    assert "<table" in response.text
    assert "<td>forecast</td>" in response.text
    assert "1" in response.text  # user ID rendered
