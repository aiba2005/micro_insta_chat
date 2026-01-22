from django.urls import path
from .views import ChatListCreateAPIView, MessageListCreateAPIView

urlpatterns = [
    path("chats/", ChatListCreateAPIView.as_view()),
    path("chats/<int:chat_id>/messages/", MessageListCreateAPIView.as_view()),
]
