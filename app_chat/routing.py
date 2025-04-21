from django.urls import re_path
from .consumers import ChatConsumer

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_name>chat_\d{1,3}(\.\d{1,3}){3})/$', ChatConsumer.as_asgi()),
]
