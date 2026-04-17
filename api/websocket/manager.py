from __future__ import annotations

from fastapi import WebSocket


class ConnectionManager:
    """Manages active WebSocket connections."""

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active_connections.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.active_connections:
            self.active_connections.remove(ws)

    async def send_json(self, data: dict, ws: WebSocket) -> None:
        await ws.send_json(data)

    async def broadcast(self, data: dict) -> None:
        for connection in self.active_connections:
            await connection.send_json(data)
