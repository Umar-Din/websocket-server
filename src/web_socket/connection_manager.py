"""
WebSocket connection manager module.

Manages WebSocket connections per channel and per user, providing methods
to send messages safely, broadcast messages, and disconnect connections.
"""

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Set, Tuple, Optional
from fastapi import WebSocket

from custom_logger.logger_manager import log


class Connection:
    """
    Represents a WebSocket connection for a specific user on a channel.

    Attributes:
        websocket (WebSocket): The WebSocket connection instance.
        channel (str): Channel name the connection belongs to.
        user_id (int): User ID associated with the connection.
        token_data (Optional[Any]): Optional token-related metadata.
    """

    def __init__(self, websocket: WebSocket, channel: str, user_id: int, token_data: Optional[Any] = None):
        self.websocket: WebSocket = websocket
        self.channel: str = channel
        self.user_id: int = int(user_id)
        self.token_data: Optional[Any] = token_data
        self.connected_at:datetime = datetime.now(timezone.utc)

    def __hash__(self) -> int:
        return id(self.websocket)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Connection) and id(self.websocket) == id(other.websocket)


class ConnectionManager:
    """
    Manages multiple WebSocket connections organized by channel and user.

    Features:
        - Add and remove connections
        - Send messages to individual users, groups, or entire channels
        - Broadcast messages to all connections
        - Safely close broken connections
    """

    def __init__(self,use_background_tasks: bool = True):
        self._by_channel: Dict[str, Set[Connection]] = defaultdict(set)
        self._by_user_on_channel: Dict[Tuple[str, int], Set[Connection]] = defaultdict(set)
        self._lock = asyncio.Lock()
        self.use_background_tasks = use_background_tasks

    async def _run_task(self, coroutines):
        if self.use_background_tasks:
            asyncio.create_task(coroutines)
        else:
            await coroutines

    async def add_connection(self, conn: Connection) -> None:
        """Add a new connection to manager."""
        async with self._lock:
            self._by_channel[conn.channel].add(conn)
            self._by_user_on_channel[(conn.channel, conn.user_id)].add(conn)

    async def disconnect(self, channel: str, conn: Connection) -> None:
        """Disconnect a specific connection from a channel."""
        async with self._lock:
            if conn in self._by_channel.get(channel, set()):
                self._by_channel[channel].remove(conn)
                if not self._by_channel[channel]:
                    del self._by_channel[channel]

            key = (channel, conn.user_id)
            if conn in self._by_user_on_channel.get(key, set()):
                self._by_user_on_channel[key].remove(conn)
                if not self._by_user_on_channel[key]:
                    del self._by_user_on_channel[key]
    
    async def logout(self, user_id: int) -> None:
        """
        Disconnect a user from all channels they are connected to.
        Cleans up all connections related to the user.
        """
        # Collect all user connections under lock
        async with self._lock:
            # Gather all connections for this user
            connections_to_close: Set[Connection] = set()
            for key, conns in self._by_user_on_channel.items():
                if key[1] == user_id:
                    connections_to_close.update(conns)

        # Close all connections safely without holding the lock
        for conn in connections_to_close:
            await self._safe_close(conn, Exception("User logged out"))

    async def send_to_user(self, channel: str, user_id: int, message: dict):
        """
        Send a message to a single user in a specific channel.
        The sending is asynchronous and safe from broken connections.
        """
        async with self._lock:
            connections: List[Connection] = list(self._by_user_on_channel.get((channel,user_id), []))
        for c in connections:
            await self._run_task(self._send_safe(c, message))
    
    async def send_to_group(self, channel: str, user_ids: Set[int], message: dict):
        """Send a message to a group of users inside a channel."""
        async with self._lock:
            connections: List[Connection] = list(self._by_channel.get(channel, []))
        for c in connections:
            if c.user_id in user_ids:
                await self._run_task(self._send_safe(c, message))

    async def broadcast(self, message: dict):
        """Broadcast a message to all connections."""
        async with self._lock:
            connections: List[Connection] = [c for conns in self._by_channel.values() for c in conns]
        for c in connections:
            await self._run_task(self._send_safe(c, message))
    
    async def broadcast_channel(self, channel: str, message: dict):
        """Broadcast a message to all connections in a channel."""
        async with self._lock:
            connections: List[Connection] = list(self._by_channel.get(channel, []))
        for c in connections:
            await self._run_task(self._send_safe(c, message))

    async def broadcast_channel(self, channel: str, message: dict) -> None:
        """Broadcast a message to all connections in a specific channel."""
        async with self._lock:
            connections: List[Connection] = list(self._by_channel.get(channel, []))

        for conn in connections:
            asyncio.create_task(self._send_safe(conn, message))

    async def disconnect_all(self, reason: str = "Server shutting down") -> None:
        """Disconnect all connections gracefully with an optional reason message."""
        async with self._lock:
            connections: List[Connection] = [conn for conns in self._by_channel.values() for conn in conns]
            self._by_channel.clear()
            self._by_user_on_channel.clear()

        for conn in connections:
            try:
                await conn.websocket.send_json({"type": "server_shutdown", "message": reason})
            except Exception as err:
                log.error(f"Error sending shutdown message to {conn.user_id}: {err}")
            finally:
                try:
                    await conn.websocket.close(code=1001, reason=reason)
                except Exception as err:
                    log.error(f"Error closing websocket for {conn.user_id}: {err}")

    async def _safe_close(self, conn: Connection, err: Exception) -> None:
        """
        Safely close a broken connection and clean it from manager.
        """
        try:
            await conn.websocket.close()
            log.info(f"Connection closed for {conn.user_id} due to: {err}")
        except Exception as close_err:
            log.error(f"Failed closing websocket for {conn.user_id}: {close_err}")

        # Cleanup internal dictionaries
        async with self._lock:
            if conn.channel in self._by_channel:
                self._by_channel[conn.channel].discard(conn)
                if not self._by_channel[conn.channel]:
                    del self._by_channel[conn.channel]

            key = (conn.channel, conn.user_id)
            if key in self._by_user_on_channel:
                self._by_user_on_channel[key].discard(conn)
                if not self._by_user_on_channel[key]:
                    del self._by_user_on_channel[key]

    async def _send_safe(self, conn: Connection, message: dict) -> None:
        """Send a message safely to a connection; closes connection if it fails."""
        try:
            await conn.websocket.send_json(message)
        except Exception as err:
            log.error(f"Error sending message to {conn.user_id}: {err}")
            await self._safe_close(conn, err)

    def get_connection_details(self) -> Dict[str,Set[Connection]]:
        return self._by_channel