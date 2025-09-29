"""
WebSocket Manager for SmartPrints API Gateway.

Handles real-time communication for workflow progress, agent status,
and HITL (Human-in-the-Loop) checkpoints.
"""

import socketio
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio
from contextlib import asynccontextmanager

from services.shared.logging import get_logger

logger = get_logger(__name__)

# Create Socket.IO server
sio = socketio.AsyncServer(
    cors_allowed_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    logger=True,
    engineio_logger=True
)

# Store active connections and subscriptions
active_connections: Dict[str, Dict[str, Any]] = {}
project_subscriptions: Dict[str, List[str]] = {}


class WebSocketManager:
    """Manages WebSocket connections and real-time events."""
    
    def __init__(self):
        self.sio = sio
        self.active_connections = active_connections
        self.project_subscriptions = project_subscriptions
    
    async def emit_workflow_progress(self, project_id: str, progress: int, message: str = ""):
        """Emit workflow progress update."""
        await self.sio.emit(
            'workflow.progress',
            {
                'project_id': project_id,
                'progress': progress,
                'message': message,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted workflow progress for project {project_id}: {progress}%")
    
    async def emit_workflow_completed(self, project_id: str, result: Dict[str, Any]):
        """Emit workflow completion."""
        await self.sio.emit(
            'workflow.completed',
            {
                'project_id': project_id,
                'result': result,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted workflow completion for project {project_id}")
    
    async def emit_workflow_failed(self, project_id: str, error: str, details: Optional[Dict[str, Any]] = None):
        """Emit workflow failure."""
        await self.sio.emit(
            'workflow.failed',
            {
                'project_id': project_id,
                'error': error,
                'details': details or {},
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted workflow failure for project {project_id}: {error}")
    
    async def emit_agent_started(self, project_id: str, agent_id: str, agent_name: str):
        """Emit agent start event."""
        await self.sio.emit(
            'agent.started',
            {
                'project_id': project_id,
                'agent_id': agent_id,
                'agent_name': agent_name,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted agent started: {agent_name} ({agent_id})")
    
    async def emit_agent_completed(self, project_id: str, agent_id: str, agent_name: str, result: Dict[str, Any]):
        """Emit agent completion."""
        await self.sio.emit(
            'agent.completed',
            {
                'project_id': project_id,
                'agent_id': agent_id,
                'agent_name': agent_name,
                'result': result,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted agent completed: {agent_name} ({agent_id})")
    
    async def emit_agent_failed(self, project_id: str, agent_id: str, agent_name: str, error: str):
        """Emit agent failure."""
        await self.sio.emit(
            'agent.failed',
            {
                'project_id': project_id,
                'agent_id': agent_id,
                'agent_name': agent_name,
                'error': error,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted agent failed: {agent_name} ({agent_id}): {error}")
    
    async def emit_hitl_checkpoint(self, project_id: str, checkpoint_id: str, checkpoint_name: str, data: Dict[str, Any]):
        """Emit HITL checkpoint."""
        await self.sio.emit(
            'workflow.checkpoint',
            {
                'project_id': project_id,
                'checkpoint_id': checkpoint_id,
                'checkpoint_name': checkpoint_name,
                'data': data,
                'timestamp': datetime.utcnow().isoformat()
            },
            room=f'project_{project_id}'
        )
        logger.info(f"Emitted HITL checkpoint: {checkpoint_name} ({checkpoint_id})")
    
    async def emit_system_status(self, status: Dict[str, Any]):
        """Emit system-wide status update."""
        await self.sio.emit('system.status', status)
        logger.info("Emitted system status update")


# Global WebSocket manager instance
websocket_manager = WebSocketManager()


# Socket.IO event handlers
@sio.event
async def connect(sid, environ):
    """Handle client connection."""
    logger.info(f"Client connected: {sid}")
    active_connections[sid] = {
        'connected_at': datetime.utcnow(),
        'subscriptions': []
    }


@sio.event
async def disconnect(sid):
    """Handle client disconnection."""
    logger.info(f"Client disconnected: {sid}")
    
    # Remove from active connections
    if sid in active_connections:
        # Clean up subscriptions
        for project_id in active_connections[sid]['subscriptions']:
            if project_id in project_subscriptions:
                project_subscriptions[project_id] = [
                    s for s in project_subscriptions[project_id] if s != sid
                ]
                if not project_subscriptions[project_id]:
                    del project_subscriptions[project_id]
        
        del active_connections[sid]


@sio.event
async def subscribe(sid, data):
    """Handle project subscription."""
    project_id = data.get('project_id')
    if not project_id:
        await sio.emit('error', {'message': 'project_id is required'}, room=sid)
        return
    
    # Join project room
    await sio.enter_room(sid, f'project_{project_id}')
    
    # Track subscription
    if sid in active_connections:
        active_connections[sid]['subscriptions'].append(project_id)
    
    if project_id not in project_subscriptions:
        project_subscriptions[project_id] = []
    project_subscriptions[project_id].append(sid)
    
    logger.info(f"Client {sid} subscribed to project {project_id}")
    await sio.emit('subscribed', {'project_id': project_id}, room=sid)


@sio.event
async def unsubscribe(sid, data):
    """Handle project unsubscription."""
    project_id = data.get('project_id')
    if not project_id:
        await sio.emit('error', {'message': 'project_id is required'}, room=sid)
        return
    
    # Leave project room
    await sio.leave_room(sid, f'project_{project_id}')
    
    # Remove subscription tracking
    if sid in active_connections:
        active_connections[sid]['subscriptions'] = [
            s for s in active_connections[sid]['subscriptions'] if s != project_id
        ]
    
    if project_id in project_subscriptions:
        project_subscriptions[project_id] = [
            s for s in project_subscriptions[project_id] if s != sid
        ]
        if not project_subscriptions[project_id]:
            del project_subscriptions[project_id]
    
    logger.info(f"Client {sid} unsubscribed from project {project_id}")
    await sio.emit('unsubscribed', {'project_id': project_id}, room=sid)


@sio.event
async def ping(sid):
    """Handle ping for connection testing."""
    await sio.emit('pong', {'timestamp': datetime.utcnow().isoformat()}, room=sid)


# Utility functions for other parts of the system
async def broadcast_workflow_update(project_id: str, update_type: str, data: Dict[str, Any]):
    """Broadcast workflow update to all subscribers."""
    await websocket_manager.sio.emit(
        f'workflow.{update_type}',
        {
            'project_id': project_id,
            **data,
            'timestamp': datetime.utcnow().isoformat()
        },
        room=f'project_{project_id}'
    )


async def broadcast_agent_update(project_id: str, agent_id: str, update_type: str, data: Dict[str, Any]):
    """Broadcast agent update to all subscribers."""
    await websocket_manager.sio.emit(
        f'agent.{update_type}',
        {
            'project_id': project_id,
            'agent_id': agent_id,
            **data,
            'timestamp': datetime.utcnow().isoformat()
        },
        room=f'project_{project_id}'
    )


def get_connection_stats() -> Dict[str, Any]:
    """Get WebSocket connection statistics."""
    return {
        'active_connections': len(active_connections),
        'project_subscriptions': len(project_subscriptions),
        'total_subscriptions': sum(len(subs) for subs in project_subscriptions.values()),
        'connections': [
            {
                'sid': sid,
                'connected_at': conn['connected_at'].isoformat(),
                'subscriptions': conn['subscriptions']
            }
            for sid, conn in active_connections.items()
        ]
    }
