import json
from typing import Any
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError

from app.core.security import decode_token
from app.websockets.events import WS_EVENT_SYSTEM
from app.websockets.manager import manager

router = APIRouter()


def _user_id_from_token(token: str) -> UUID | None:
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        return UUID(str(payload["sub"]))
    except (JWTError, ValueError, KeyError):
        return None


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    token = websocket.query_params.get("token")
    user_id: UUID | None = None
    if token:
        user_id = _user_id_from_token(token)
    if user_id is None:
        await websocket.close(code=4401)
        return

    await manager.connect(user_id, websocket)
    await manager.send_personal(
        user_id,
        {"event": WS_EVENT_SYSTEM, "payload": {"status": "connected"}},
    )
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg: dict[str, Any] = json.loads(raw)
            except json.JSONDecodeError:
                continue
            action = msg.get("action")
            if action == "join_room" and isinstance(msg.get("room"), str):
                manager.join_room(websocket, msg["room"])
            elif action == "leave_room" and isinstance(msg.get("room"), str):
                manager.leave_room(websocket, msg["room"])
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
