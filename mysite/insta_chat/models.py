from django.db import models

class Chat(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

class ChatParticipant(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="participants")
    user_id = models.IntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["chat", "user_id"], name="uniq_chat_user")
        ]

class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    author_id = models.IntegerField()
    text = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to="message_images/", null=True, blank=True)
    video = models.FileField(upload_to="message_videos/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
