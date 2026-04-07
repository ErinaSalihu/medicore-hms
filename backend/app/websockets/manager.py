from __future__ import annotations

import json
from collections import defaultdict
from typing import Any
from uuid import UUID

from fastapi import WebSocket
from starlette.websockets import WebSocketState


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[UUID, list[WebSocket]] = defaultdict(list)
        self._rooms: dict[str, set[WebSocket]] = defaultdict(set)
        self._socket_rooms: dict[WebSocket, set[str]] = defaultdict(set)

    async def connect(self, user_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[user_id].append(websocket)

    def disconnect(self, user_id: UUID, websocket: WebSocket) -> None:
        rooms = list(self._socket_rooms.get(websocket, set()))
        for room in rooms:
            self.leave_room(websocket, room)
        conns = self._connections.get(user_id)
        if conns and websocket in conns:
            conns.remove(websocket)
        if conns is not None and len(conns) == 0:
            del self._connections[user_id]

    def join_room(self, websocket: WebSocket, room: str) -> None:
        self._rooms[room].add(websocket)
        self._socket_rooms[websocket].add(room)

    def leave_room(self, websocket: WebSocket, room: str) -> None:
        if room in self._rooms:
            self._rooms[room].discard(websocket)
            if not self._rooms[room]:
                del self._rooms[room]
        self._socket_rooms[websocket].discard(room)

    async def send_personal(self, user_id: UUID, message: dict[str, Any]) -> None:
        data = json.dumps(message, default=str)
        dead: list[WebSocket] = []
        for ws in self._connections.get(user_id, []):
            if ws.client_state != WebSocketState.CONNECTED:
                dead.append(ws)
                continue
            await ws.send_text(data)
        for ws in dead:
            self.disconnect(user_id, ws)

    async def broadcast_room(self, room: str, message: dict[str, Any]) -> None:
        data = json.dumps(message, default=str)
        stale: list[WebSocket] = []
        for ws in list(self._rooms.get(room, set())):
            if ws.client_state != WebSocketState.CONNECTED:
                stale.append(ws)
                continue
            await ws.send_text(data)
        for ws in stale:
            self._rooms[room].discard(ws)

    async def broadcast_all(self, message: dict[str, Any]) -> None:
        data = json.dumps(message, default=str)
        seen: set[WebSocket] = set()
        for user_id, sockets in list(self._connections.items()):
            for ws in sockets:
                if ws in seen:
                    continue
                seen.add(ws)
                if ws.client_state == WebSocketState.CONNECTED:
                    await ws.send_text(data)


manager = ConnectionManager()
