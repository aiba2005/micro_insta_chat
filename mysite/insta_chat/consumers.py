import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from .models import ChatParticipant, Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user", AnonymousUser())
        if not getattr(user, "is_authenticated", False):
            await self.close()
            return

        self.chat_id = int(self.scope["url_route"]["kwargs"]["chat_id"])
        ok = await self._is_participant(user.id, self.chat_id)
        if not ok:
            await self.close()
            return

        self.group_name = f"chat_{self.chat_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        user = self.scope["user"]
        payload = json.loads(text_data or "{}")
        text = payload.get("text", "")

        msg = await self._save_message(self.chat_id, user.id, text)

        await self.channel_layer.group_send(
            self.group_name,
            {"type": "chat.message", "message": {
                "id": msg["id"],
                "chat_id": self.chat_id,
                "author_id": user.id,
                "text": text,
                "created_at": msg["created_at"],
            }},
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event["message"]))

    @database_sync_to_async
    def _is_participant(self, user_id: int, chat_id: int) -> bool:
        return ChatParticipant.objects.filter(chat_id=chat_id, user_id=user_id).exists()

    @database_sync_to_async
    def _save_message(self, chat_id: int, author_id: int, text: str):
        m = Message.objects.create(chat_id=chat_id, author_id=author_id, text=text)
        return {"id": m.id, "created_at": m.created_at.isoformat()}
