"""
FastAPI Native WebSocket Manager for SmartPrints
Handles real-time communication for workflow progress, agent status,
and HITL (Human-in-the-Loop) checkpoints.
"""

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import logging

from services.shared.logging import get_logger

logger = get_logger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and real-time events."""
    
    def __init__(self):
        # Room-based connections: {project_id: [websocket1, websocket2]}
        self.active_connections: Dict[str, List[WebSocket]] = {}
        # User connections: {user_id: [websocket1, websocket2]}  
        self.user_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room_id: str, user_id: str = None):
        """Connect a WebSocket to a room and optionally track by user."""
        await websocket.accept()
        
        # Add to room
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        self.active_connections[room_id].append(websocket)
        
        # Add to user connections if provided
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)
            
        logger.info(f"WebSocket connected to room {room_id}")

    async def disconnect(self, websocket: WebSocket, room_id: str, user_id: str = None):
        """Disconnect a WebSocket from a room and user tracking."""
        # Remove from room
        if room_id in self.active_connections:
            if websocket in self.active_connections[room_id]:
                self.active_connections[room_id].remove(websocket)
                
        # Remove from user connections
        if user_id and user_id in self.user_connections:
            if websocket in self.user_connections[user_id]:
                self.user_connections[user_id].remove(websocket)
                
        logger.info(f"WebSocket disconnected from room {room_id}")

    async def send_to_room(self, room_id: str, message: dict):
        """Send message to all connections in a room."""
        if room_id not in self.active_connections:
            return
            
        dead_connections = []
        for connection in self.active_connections[room_id]:
            try:
                await connection.send_text(json.dumps(message))
            except:
                dead_connections.append(connection)
                
        # Clean up dead connections
        for dead_conn in dead_connections:
            self.active_connections[room_id].remove(dead_conn)

    async def send_to_user(self, user_id: str, message: dict):
        """Send message to all user's connections."""
        if user_id not in self.user_connections:
            return
            
        dead_connections = []
        for connection in self.user_connections[user_id]:
            try:
                await connection.send_text(json.dumps(message))
            except:
                dead_connections.append(connection)
                
        # Clean up dead connections
        for dead_conn in dead_connections:
            self.user_connections[user_id].remove(dead_conn)

    async def emit_workflow_progress(self, project_id: str, progress: int, message: str = ""):
        """Emit workflow progress update."""
        await self.send_to_room(project_id, {
            "type": "workflow.progress",
            "data": {
                "project_id": project_id,
                "progress": progress,
                "message": message,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted workflow progress for project {project_id}: {progress}%")
    
    async def emit_workflow_completed(self, project_id: str, result: Dict[str, Any]):
        """Emit workflow completion."""
        await self.send_to_room(project_id, {
            "type": "workflow.completed",
            "data": {
                "project_id": project_id,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted workflow completion for project {project_id}")
    
    async def emit_workflow_failed(self, project_id: str, error: str, details: Optional[Dict[str, Any]] = None):
        """Emit workflow failure."""
        await self.send_to_room(project_id, {
            "type": "workflow.failed",
            "data": {
                "project_id": project_id,
                "error": error,
                "details": details or {},
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted workflow failure for project {project_id}: {error}")
    
    async def emit_agent_started(self, project_id: str, agent_id: str, agent_name: str):
        """Emit agent start event."""
        await self.send_to_room(project_id, {
            "type": "agent.started",
            "data": {
                "project_id": project_id,
                "agent_id": agent_id,
                "agent_name": agent_name,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted agent started: {agent_name} ({agent_id})")
    
    async def emit_agent_completed(self, project_id: str, agent_id: str, agent_name: str, result: Dict[str, Any]):
        """Emit agent completion."""
        await self.send_to_room(project_id, {
            "type": "agent.completed",
            "data": {
                "project_id": project_id,
                "agent_id": agent_id,
                "agent_name": agent_name,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted agent completed: {agent_name} ({agent_id})")
    
    async def emit_agent_failed(self, project_id: str, agent_id: str, agent_name: str, error: str):
        """Emit agent failure."""
        await self.send_to_room(project_id, {
            "type": "agent.failed",
            "data": {
                "project_id": project_id,
                "agent_id": agent_id,
                "agent_name": agent_name,
                "error": error,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted agent failed: {agent_name} ({agent_id}): {error}")
    
    async def emit_hitl_checkpoint(self, project_id: str, checkpoint_id: str, checkpoint_name: str, data: Dict[str, Any]):
        """Emit HITL checkpoint."""
        await self.send_to_room(project_id, {
            "type": "workflow.checkpoint",
            "data": {
                "project_id": project_id,
                "checkpoint_id": checkpoint_id,
                "checkpoint_name": checkpoint_name,
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }
        })
        logger.info(f"Emitted HITL checkpoint: {checkpoint_name} ({checkpoint_id})")
    
    async def emit_system_status(self, status: Dict[str, Any]):
        """Emit system-wide status update."""
        await self.send_to_room("global", {
            "type": "system.status",
            "data": status
        })
        logger.info("Emitted system status update")

    def get_connection_stats(self) -> Dict[str, Any]:
        """Get WebSocket connection statistics."""
        return {
            'active_rooms': len(self.active_connections),
            'active_users': len(self.user_connections),
            'total_connections': sum(len(conns) for conns in self.active_connections.values()),
            'rooms': list(self.active_connections.keys()),
            'users': list(self.user_connections.keys())
        }


# Global WebSocket manager instance
websocket_manager = WebSocketManager()


# Utility functions for other parts of the system
async def broadcast_workflow_update(project_id: str, update_type: str, data: Dict[str, Any]):
    """Broadcast workflow update to all subscribers."""
    await websocket_manager.send_to_room(project_id, {
        "type": f"workflow.{update_type}",
        "data": {
            "project_id": project_id,
            **data,
            "timestamp": datetime.utcnow().isoformat()
        }
    })


async def broadcast_agent_update(project_id: str, agent_id: str, update_type: str, data: Dict[str, Any]):
    """Broadcast agent update to all subscribers."""
    await websocket_manager.send_to_room(project_id, {
        "type": f"agent.{update_type}",
        "data": {
            "project_id": project_id,
            "agent_id": agent_id,
            **data,
            "timestamp": datetime.utcnow().isoformat()
        }
    })


def get_connection_stats() -> Dict[str, Any]:
    """Get WebSocket connection statistics."""
    return websocket_manager.get_connection_stats()
