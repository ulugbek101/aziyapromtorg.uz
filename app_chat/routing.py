from django.urls import re_path
from .consumers import ChatConsumer

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_name>chat_\d+\.\d+\.\d+\.\d+_.+)/$', ChatConsumer.as_asgi()),
]
