"""
WebSocket Server and Notification Engine
Provides real-time updates and notifications for risk intelligence platform.
"""

from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
import json
import asyncio


class NotificationType(Enum):
    """Notification types."""
    RISK_THRESHOLD_BREACH = "risk_threshold_breach"
    CRISIS_AGENT_ACTIVATED = "crisis_agent_activated"
    SCHEDULE_OPTIMIZER_ACTIVATED = "schedule_optimizer_activated"
    PREDICTION_DRIFT = "prediction_drift"
    WORKFLOW_COMPLETE = "workflow_complete"
    WORKFLOW_ERROR = "workflow_error"
    AGENT_PROGRESS = "agent_progress"


@dataclass
class Notification:
    """Notification data structure."""
    notification_id: str
    type: NotificationType
    title: str
    message: str
    severity: str  # "info", "warning", "error", "critical"
    timestamp: str
    metadata: Dict[str, Any] = None
    tenant_id: Optional[str] = None
    user_id: Optional[str] = None
    
    def __post_init__(self):
        """Set timestamp if not provided."""
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class NotificationEngine:
    """
    Notification engine for sending alerts and updates.
    """
    
    def __init__(self):
        """Initialize notification engine."""
        self.notifications: List[Notification] = []
        self.subscribers: Dict[str, List[Callable]] = {}
    
    def notify(
        self,
        notification_type: NotificationType,
        title: str,
        message: str,
        severity: str = "info",
        metadata: Optional[Dict[str, Any]] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> str:
        """
        Create and send a notification.
        
        Args:
            notification_type: Type of notification
            title: Notification title
            message: Notification message
            severity: Severity level
            metadata: Optional metadata
            tenant_id: Optional tenant identifier
            user_id: Optional user identifier
            
        Returns:
            str: Notification ID
        """
        import uuid
        notification_id = str(uuid.uuid4())
        
        notification = Notification(
            notification_id=notification_id,
            type=notification_type,
            title=title,
            message=message,
            severity=severity,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {},
            tenant_id=tenant_id,
            user_id=user_id
        )
        
        self.notifications.append(notification)
        
        # Notify subscribers
        if notification_type.value in self.subscribers:
            for callback in self.subscribers[notification_type.value]:
                try:
                    callback(notification)
                except Exception as e:
                    print(f"Error in notification callback: {e}")
        
        return notification_id
    
    def subscribe(self, notification_type: NotificationType, callback: Callable):
        """
        Subscribe to notifications of a specific type.
        
        Args:
            notification_type: Type of notification to subscribe to
            callback: Callback function
        """
        if notification_type.value not in self.subscribers:
            self.subscribers[notification_type.value] = []
        self.subscribers[notification_type.value].append(callback)
    
    def get_notifications(
        self,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Notification]:
        """
        Get notifications, optionally filtered.
        
        Args:
            tenant_id: Optional tenant filter
            user_id: Optional user filter
            limit: Maximum number of results
            
        Returns:
            List[Notification]: List of notifications
        """
        filtered = self.notifications
        
        if tenant_id:
            filtered = [n for n in filtered if n.tenant_id == tenant_id]
        if user_id:
            filtered = [n for n in filtered if n.user_id == user_id]
        
        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)[:limit]


class WebSocketServer:
    """
    WebSocket server for real-time communication.
    Note: This is a design/interface. Full implementation requires WebSocket library.
    """
    
    def __init__(self, notification_engine: NotificationEngine):
        """
        Initialize WebSocket server.
        
        Args:
            notification_engine: Notification engine instance
        """
        self.notification_engine = notification_engine
        self.connections: Dict[str, Any] = {}  # connection_id -> websocket
        self.tenant_connections: Dict[str, List[str]] = {}  # tenant_id -> [connection_ids]
    
    async def handle_connection(self, websocket, tenant_id: Optional[str] = None):
        """
        Handle new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            tenant_id: Optional tenant identifier
        """
        import uuid
        connection_id = str(uuid.uuid4())
        self.connections[connection_id] = websocket
        
        if tenant_id:
            if tenant_id not in self.tenant_connections:
                self.tenant_connections[tenant_id] = []
            self.tenant_connections[tenant_id].append(connection_id)
        
        try:
            # Subscribe to notifications
            async def send_notification(notification: Notification):
                if tenant_id is None or notification.tenant_id == tenant_id:
                    await websocket.send(json.dumps({
                        "type": "notification",
                        "data": {
                            "id": notification.notification_id,
                            "type": notification.type.value,
                            "title": notification.title,
                            "message": notification.message,
                            "severity": notification.severity,
                            "timestamp": notification.timestamp,
                            "metadata": notification.metadata
                        }
                    }))
            
            # Subscribe to all notification types
            for notif_type in NotificationType:
                self.notification_engine.subscribe(notif_type, send_notification)
            
            # Keep connection alive
            while True:
                message = await websocket.recv()
                # Handle incoming messages if needed
                await self.handle_message(connection_id, message)
                
        except Exception as e:
            print(f"WebSocket connection error: {e}")
        finally:
            # Cleanup
            if connection_id in self.connections:
                del self.connections[connection_id]
            if tenant_id and tenant_id in self.tenant_connections:
                self.tenant_connections[tenant_id].remove(connection_id)
    
    async def handle_message(self, connection_id: str, message: str):
        """
        Handle incoming WebSocket message.
        
        Args:
            connection_id: Connection identifier
            message: Message content
        """
        try:
            data = json.loads(message)
            message_type = data.get("type")
            
            if message_type == "subscribe":
                # Handle subscription requests
                pass
            elif message_type == "ping":
                # Respond to ping
                if connection_id in self.connections:
                    await self.connections[connection_id].send(json.dumps({"type": "pong"}))
        except Exception as e:
            print(f"Error handling message: {e}")
    
    async def broadcast_workflow_update(
        self,
        tenant_id: str,
        update: Dict[str, Any]
    ):
        """
        Broadcast workflow update to connected clients.
        
        Args:
            tenant_id: Tenant identifier
            update: Update data
        """
        if tenant_id in self.tenant_connections:
            message = json.dumps({
                "type": "workflow_update",
                "data": update
            })
            
            for connection_id in self.tenant_connections[tenant_id]:
                if connection_id in self.connections:
                    try:
                        await self.connections[connection_id].send(message)
                    except Exception:
                        # Connection closed, remove it
                        if connection_id in self.connections:
                            del self.connections[connection_id]
                        self.tenant_connections[tenant_id].remove(connection_id)

