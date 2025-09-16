"""
Main entry point for the FastAPI WebSocket server.

This module initializes the FastAPI application, sets up middleware,
manages the application lifespan including Redis and WebSocket connections,
and includes WebSocket routers.
"""

import json
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from redis_manager.redis_client import REDIS, redis_listener
from custom_logger.logger_manager import log
from ws_channels.router import router, manager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Async context manager to handle application startup and shutdown.

    Startup:
        - Initializes Redis client.
        - Starts Redis listener task.

    Shutdown:
        - Cancels Redis listener task.
        - Closes Redis connection gracefully.
        - Disconnects all WebSocket connections.

    Args:
        app (FastAPI): FastAPI application instance.
    """
    # --- Startup ---
    app.state.redis = REDIS
    app.state.redis_task = asyncio.create_task(redis_listener(app, manager))

    yield  # Application runs here

    # --- Shutdown ---
    try:
        app.state.redis_task.cancel()
        await app.state.redis_task
    except Exception as exc:
        log.error(f"Error cancelling Redis task: {exc}")

    try:
        await REDIS.close()
    except Exception as exc:
        log.error(f"Error closing Redis connection: {exc}")

    try:
        await manager.disconnect_all(reason="Server shutting down")
    except Exception as exc:
        log.error(f"Error closing WebSocket connections: {exc}")


# Initialize FastAPI application
app = FastAPI(lifespan=lifespan)

# Setup CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=json.loads(settings.ALLOWED_ORIGINS),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Include WebSocket router
app.include_router(router)


# Optional: run with `python main.py` for testing using uvicorn
if __name__ == "__main__":
    print(
        f"FastAPI"
    )
