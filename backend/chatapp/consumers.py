import json
from collections import defaultdict

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from .models import ChatMessage


class ChatConsumer(AsyncWebsocketConsumer):
    # In-memory room presence tracker for single-process development.
    active_connections = defaultdict(set)

    async def connect(self) -> None:
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        self.active_connections[self.room_group_name].add(self.channel_name)
        await self.broadcast_user_count()

    async def disconnect(self, close_code: int) -> None:
        connections = self.active_connections.get(self.room_group_name, set())
        connections.discard(self.channel_name)
        if not connections and self.room_group_name in self.active_connections:
            del self.active_connections[self.room_group_name]

        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        await self.broadcast_user_count()

    async def receive(self, text_data: str) -> None:
        try:
            payload = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send_json(
                {
                    "type": "error",
                    "message": "Invalid JSON payload.",
                }
            )
            return

        event_type = payload.get("type", "message")
        if event_type == "typing":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "typing_event",
                    "username": str(payload.get("username", "Anonymous")).strip()[:60]
                    or "Anonymous",
                    "is_typing": bool(payload.get("is_typing", False)),
                },
            )
            return

        username = str(payload.get("username", "Anonymous")).strip()[:60] or "Anonymous"
        message_text = str(payload.get("message", "")).strip()

        if not message_text:
            await self.send_json(
                {
                    "type": "error",
                    "message": "Message cannot be empty.",
                }
            )
            return

        db_message = await self.save_message(username=username, message=message_text)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "username": db_message.username,
                "message": db_message.message,
                "timestamp": db_message.created_at.isoformat(),
            },
        )

    async def chat_message(self, event: dict) -> None:
        await self.send_json(
            {
                "type": "message",
                "username": event["username"],
                "message": event["message"],
                "timestamp": event["timestamp"],
            }
        )

    async def user_count_event(self, event: dict) -> None:
        await self.send_json(
            {
                "type": "user_count",
                "count": event["count"],
            }
        )

    async def typing_event(self, event: dict) -> None:
        await self.send_json(
            {
                "type": "typing",
                "username": event["username"],
                "is_typing": event["is_typing"],
            }
        )

    async def broadcast_user_count(self) -> None:
        count = len(self.active_connections.get(self.room_group_name, set()))
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "user_count_event",
                "count": count,
            },
        )

    @sync_to_async
    def save_message(self, username: str, message: str) -> ChatMessage:
        return ChatMessage.objects.create(
            room_name=self.room_name,
            username=username,
            message=message,
        )

    async def send_json(self, payload: dict) -> None:
        await self.send(text_data=json.dumps(payload))
