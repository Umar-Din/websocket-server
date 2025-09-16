import pytest
from unittest.mock import AsyncMock
import json
import asyncio
from redis_manager import redis_client
from fastapi import FastAPI
from web_socket.connection_manager import ConnectionManager

@pytest.mark.asyncio
async def test_redis_listener(async_redis_mock):
    app = FastAPI()
    app.state.redis = async_redis_mock
    manager = ConnectionManager()

    # Mock pubsub
    mock_pubsub = AsyncMock()
    async_redis_mock.pubsub.return_value = mock_pubsub
    mock_pubsub.listen.return_value.__aiter__.return_value = [
        {"type": "message", "channel": "socketserver", "data": json.dumps({"channel_name":"system","message":{"msg":"hi"},"users":None})}
    ]
    # cancel task immediately after run
    with pytest.raises(asyncio.CancelledError):
        task = asyncio.create_task(redis_client.redis_listener(app, manager))
        task.cancel()
        await task

