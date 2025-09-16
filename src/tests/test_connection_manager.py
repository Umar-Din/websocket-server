import pytest
from unittest.mock import AsyncMock
from web_socket.connection_manager import Connection, ConnectionManager

@pytest.mark.websocket
@pytest.mark.asyncio
async def test_add_disconnect_connection():
    manager = ConnectionManager()
    mock_ws = AsyncMock()
    conn = Connection(mock_ws, "test-channel", 1)
    await manager.add_connection(conn)
    assert conn in manager._by_channel["test-channel"]
    await manager.disconnect("test-channel", conn)
    assert "test-channel" not in manager._by_channel

@pytest.mark.websocket
@pytest.mark.asyncio
async def test_broadcast():
    manager = ConnectionManager(use_background_tasks=False)  # run tasks immediately
    mock_ws = AsyncMock()
    conn = Connection(mock_ws, "test-channel", 1)
    await manager.add_connection(conn)

    await manager.broadcast({"msg": "hello"})

    mock_ws.send_json.assert_called_once_with({"msg": "hello"})


@pytest.mark.websocket
@pytest.mark.asyncio
async def test_logout_user_from_multiple_channels():
    manager = ConnectionManager(use_background_tasks=False)
    
    # Mock websockets for the same user on different channels
    mock_ws1 = AsyncMock()
    mock_ws2 = AsyncMock()
    mock_ws3 = AsyncMock()
    
    # User 1 connected to three different channels
    conn1 = Connection(mock_ws1, "channel-1", 1)
    conn2 = Connection(mock_ws2, "channel-2", 1)
    conn3 = Connection(mock_ws3, "channel-3", 1)
    
    # Add connections
    await manager.add_connection(conn1)
    await manager.add_connection(conn2)
    await manager.add_connection(conn3)
    
    # Verify connections exist
    assert conn1 in manager._by_channel["channel-1"]
    assert conn2 in manager._by_channel["channel-2"]
    assert conn3 in manager._by_channel["channel-3"]
    
    # Logout user 1
    await manager.logout(1)
    
    # Verify user removed from all channels
    assert "channel-1" not in manager._by_channel or conn1 not in manager._by_channel.get("channel-1", set())
    assert "channel-2" not in manager._by_channel or conn2 not in manager._by_channel.get("channel-2", set())
    assert "channel-3" not in manager._by_channel or conn3 not in manager._by_channel.get("channel-3", set())
    
    # Verify websockets were closed
    mock_ws1.close.assert_awaited_once()
    mock_ws2.close.assert_awaited_once()
    mock_ws3.close.assert_awaited_once()
