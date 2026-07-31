from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict
from .service import process_message

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active[client_id] = websocket

    async def disconnect(self, client_id: str):
        self.active.pop(client_id, None)

    async def send_json(self, client_id: str, data: dict):
        ws = self.active.get(client_id)
        if ws:
            await ws.send_json(data)


manager = ConnectionManager()


@router.websocket("/ws/child/{child_id}")
async def child_socket(websocket: WebSocket, child_id: int):
    client_id = f"child-{child_id}"
    await manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_json()
            parent_id = data.get("parent_id")
            content = data.get("content", "")

            result = await process_message(parent_id, child_id, content)
            await manager.send_json(client_id, result)
    except WebSocketDisconnect:
        await manager.disconnect(client_id)
