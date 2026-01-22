from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Chat, ChatParticipant, Message
from .serializers import ChatSerializer, MessageSerializer

class ChatListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ChatSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Chat.objects.filter(participants__user_id=self.request.user.id).order_by("-created_at")

    def perform_create(self, serializer):
        ids = set(self.request.data.get("participant_ids", []))
        ids.add(self.request.user.id)
        serializer.save(participant_ids=list(ids))

class MessageListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        chat_id = self.kwargs["chat_id"]
        if not ChatParticipant.objects.filter(chat_id=chat_id, user_id=self.request.user.id).exists():
            raise PermissionDenied("Not a participant")
        return Message.objects.filter(chat_id=chat_id).order_by("created_at")

    def perform_create(self, serializer):
        chat_id = self.kwargs["chat_id"]
        if not ChatParticipant.objects.filter(chat_id=chat_id, user_id=self.request.user.id).exists():
            raise PermissionDenied("Not a participant")
        serializer.save(chat_id=chat_id, author_id=self.request.user.id)
