"""
WebSocket router module.

This module defines the WebSocket endpoint for clients to connect to specific channels.
It handles authentication, manages WebSocket connections, and processes messages.
"""

from collections import defaultdict
from datetime import datetime, timezone
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from typing import Dict, List, Optional

from auth.token_schema import TokenData
from auth.auth_service import validate_token, verify_service_token
from custom_exceptions.exceptions import ApiCallException, InvalidJwtPayload, InvalidJwtToken, JwtRequired, NotValidToken
from web_socket.connection_manager import Connection, ConnectionManager
from custom_logger.logger_manager import log

router = APIRouter()
manager = ConnectionManager()


@router.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str) -> None:
    """
    WebSocket endpoint for connecting to a specific channel.

    Handles authentication using the Authorization token,
    maintains connection in the ConnectionManager, and listens for messages.

    Args:
        websocket (WebSocket): WebSocket connection instance.
        channel (str): Name of the channel to connect to.
    """
    await websocket.accept()

    # Extract token from headers
    token: Optional[str] = websocket.headers.get("Authorization")
    # some browsers don not allow to mutate heades during handshake
    # for those need to accept token form query prams
    if token is None:
        await websocket.send_json(
            {"type": "error", "code": 401, "message": "Authentication required"}
        )
        await websocket.close(code=1008, reason="Authentication required")
        return

    # Validate token
    try:
        token_data: TokenData = validate_token(token=token)
    except (
        NotValidToken, ApiCallException, InvalidJwtToken, InvalidJwtPayload, JwtRequired
    ) as validation_err:
        await websocket.send_json(
            {"type": "error", "code": 401, "message": "Authentication required"}
        )
        await websocket.close(code=1008, reason=str(validation_err))
        return
    except Exception as unknown_exception:
        log.error(f"Unexpected error during token validation: {unknown_exception}")
        await websocket.close(code=1011, reason="Internal server error")
        return

    # Register connection
    conn: Connection = Connection(
        websocket=websocket,
        channel=channel,
        user_id=token_data.user_id
    )
    await manager.add_connection(conn)
    await websocket.send_json({"type": "connected", "channel": channel})

    # Message handling loop
    try:
        while True:
            msg: str = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_text("pong")
            elif msg == "logout":
                await websocket.send_json(
                    {"type": "logout", "message": "You have been logged out."}
                )
                await manager.disconnect(channel, conn)
                await websocket.close(code=1000, reason="User logged out")
                break
    except WebSocketDisconnect as ws_disconnect:
        log.info(f"WebSocket disconnected: {ws_disconnect}")
        await manager.disconnect(channel, conn)
    except Exception as err:
        log.error(f"Error in WebSocket loop: {err}")
        await manager.disconnect(channel, conn)
        try:
            await websocket.close(code=1011, reason="Internal server error")
        except Exception as close_err:
            log.error(f"Failed to close WebSocket: {close_err}")


@router.get("/ws/connections", response_class=HTMLResponse)
def get_connection_details(service_token: str = Query(...)) -> HTMLResponse:
    """
    Retrieve active WebSocket connection details and display them in an HTML table.

    Args:
        service_token (str): Service authentication token for validating the request.

    Returns:
        HTMLResponse: A rendered HTML table showing active connections grouped by user,
        with channel names and connection durations.
    """
    # Authenticate request
    if not verify_service_token(service_token):
        return HTMLResponse(content="<h3>Authentication Required*</h3>", status_code=401)

    connections = manager.get_connection_details()
    group_by_user: Dict[int, List] = defaultdict(list)

    # Group connections by user
    for conns in connections.values():
        for conn in conns:
            group_by_user[conn.user_id].append(conn)

    now = datetime.now(timezone.utc)

    # Build HTML table
    html = """
    <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; text-align: left;">
        <tr>
            <th>User ID</th>
            <th>Channel</th>
            <th>Duration</th>
        </tr>
    """

    for user_id, conns in group_by_user.items():
        row_span = len(conns)

        for idx, conn in enumerate(conns):
            duration = now - conn.connected_at
            formatted_duration = str(duration).split(".")[0]  # HH:MM:SS

            if idx == 0:
                html += f"""
                <tr>
                    <td rowspan="{row_span}">{user_id}</td>
                    <td>{conn.channel}</td>
                    <td>{formatted_duration}</td>
                </tr>
                """
            else:
                html += f"""
                <tr>
                    <td>{conn.channel}</td>
                    <td>{formatted_duration}</td>
                </tr>
                """

    html += "</table>"
    return HTMLResponse(content=html)