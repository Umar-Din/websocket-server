"""
Redis client and listener module.

Provides a Redis connection instance and listens to messages published
to Redis channels to forward them to WebSocket connections managed by
ConnectionManager.
"""

import asyncio
import json
from typing import Any
from fastapi import FastAPI
import redis.asyncio as redis

from config import settings
from web_socket.connection_manager import ConnectionManager
from custom_logger.logger_manager import log

# Singleton Redis client
REDIS: redis.Redis = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    username=settings.REDIS_USER,
    password=settings.REDIS_PASSWORD or None,
    db=settings.REDIS_DB or None,
    decode_responses=True  # ensures Redis returns strings instead of bytes
)


async def redis_listener(app: FastAPI, manager: ConnectionManager) -> None:
    """
    Listen for messages on Redis and forward them to WebSocket clients.

    Args:
        app (FastAPI): The FastAPI application instance.
        manager (ConnectionManager): The WebSocket connection manager.

    Raises:
        asyncio.CancelledError: If the listener task is cancelled.
    """
    pubsub = app.state.redis.pubsub(ignore_subscribe_messages=True)
    await pubsub.psubscribe(settings.REDIS_CHANNEL)  # Subscribe to Redis channel

    try:
        async for msg in pubsub.listen():
            if not msg:
                continue

            msg_type = msg.get("type")
            if msg_type not in ("pmessage", "message"):
                continue

            channel: str = msg.get("channel")
            data_raw: str = msg.get("data")
            if not channel or data_raw is None:
                continue

            try:
                payload: dict[str, Any] = json.loads(data_raw)
            except Exception as parse_err:
                log.error(f"Failed to parse Redis message: {parse_err}")
                continue

            # Extract payload fields
            channel_name: str = payload.get("channel_name")
            users: Any = payload.get("users")
            message: Any = payload.get("message")

            if not channel_name:
                log.info("Received message without channel_name. Skipping.")
                continue

            # Broadcast to all if channel_name is 'system'
            if (channel_name == "logout") and (users is not None) and isinstance(users,int):
                asyncio.create_task(manager.logout(users))
            
            elif channel_name == "system":
                asyncio.create_task(manager.broadcast(message))
            # Send to a single user
            elif isinstance(users, int):
                asyncio.create_task(manager.send_to_user(channel_name, users, message))
            # Send to a group of users
            elif isinstance(users, list):
                asyncio.create_task(manager.send_to_group(channel_name, set(users), message))
            # Send to channel
            else:
                asyncio.create_task(manager.broadcast_channel(channel_name, message))

    except asyncio.CancelledError as cancel_err:
        log.error(f"Redis listener task was cancelled: {cancel_err}")
        await pubsub.unsubscribe()
        raise cancel_err
    except Exception as err:
        log.error(f"Redis listener encountered an error: {err}")
    finally:
        await pubsub.close()
