from rest_framework import serializers
from .models import Chat, ChatParticipant, Message

class ChatSerializer(serializers.ModelSerializer):
    participant_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True)
    participants = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Chat
        fields = ["id", "created_at", "participant_ids", "participants"]
        read_only_fields = ["id", "created_at", "participants"]

    def get_participants(self, obj):
        return list(obj.participants.values_list("user_id", flat=True))

    def create(self, validated_data):
        ids = set(validated_data.pop("participant_ids", []))
        chat = Chat.objects.create()
        for uid in ids:
            ChatParticipant.objects.create(chat=chat, user_id=uid)
        return chat

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "chat", "author_id", "text", "image", "video", "created_at"]
        read_only_fields = ["author_id", "created_at"]
