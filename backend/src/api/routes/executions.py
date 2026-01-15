from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Optional
import json
import asyncio
from datetime import datetime

from src.models.execution import Execution, ExecutionStatus
from src.database import db

router = APIRouter()


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, execution_id: str):
        await websocket.accept()
        self.active_connections[execution_id] = websocket
        # Send initial status
        await self.send_personal_message(
            {"type": "status", "status": "connected", "execution_id": execution_id},
            execution_id,
        )

    def disconnect(self, execution_id: str):
        if execution_id in self.active_connections:
            del self.active_connections[execution_id]

    async def send_personal_message(self, message: dict, execution_id: str):
        if execution_id in self.active_connections:
            await self.active_connections[execution_id].send_text(json.dumps(message))

    async def send_progress_update(self, execution_id: str, progress: float):
        """Send progress update to specific execution"""
        message = {
            "type": "progress",
            "execution_id": execution_id,
            "progress": progress,
            "timestamp": datetime.utcnow().isoformat(),
        }
        await self.send_personal_message(message, execution_id)

    async def send_execution_status_update(
        self,
        execution_id: str,
        status: str,
        output_data: Optional[dict] = None,
        error: Optional[str] = None,
    ):
        """Send status update to specific execution"""
        message = {
            "type": "status",
            "execution_id": execution_id,
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
        }
        if output_data is not None:
            message["output_data"] = output_data
        if error is not None:
            message["error"] = error
        await self.send_personal_message(message, execution_id)

    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)


manager = ConnectionManager()


@router.get("/", response_model=List[Execution])
async def get_executions():
    """Get all agent executions"""
    try:
        executions = await db.get_executions()
        return executions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{execution_id}", response_model=Execution)
async def get_execution(execution_id: str):
    """Get a specific execution by ID"""
    try:
        execution = await db.get_execution(execution_id)
        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")
        return execution
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/{execution_id}/stream")
async def websocket_endpoint(websocket: WebSocket, execution_id: str):
    """WebSocket endpoint for real-time execution updates"""
    await manager.connect(websocket, execution_id)
    try:
        while True:
            # Keep connection alive and send updates
            await asyncio.sleep(1)
            # TODO: Send actual execution updates
    except WebSocketDisconnect:
        manager.disconnect(execution_id)
