#!/usr/bin/env python3
"""
Standalone Socket.IO Server for SmartPrints
Runs on port 8002 to avoid conflicts with other services
"""

import asyncio
import socketio
from services.shared.websocket import sio, websocket_manager
from services.shared.logging import setup_logging, get_logger

# Setup logging
setup_logging("smartprints-socketio-server")
logger = get_logger(__name__)

async def main():
    """Run the Socket.IO server."""
    logger.info("Starting SmartPrints Socket.IO Server on port 8002")
    
    # Create a simple ASGI app with just Socket.IO
    app = socketio.ASGIApp(sio)
    
    # Run the server
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8002,
        log_level="info"
    )

if __name__ == "__main__":
    asyncio.run(main())
