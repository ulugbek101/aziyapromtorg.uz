from django.urls import re_path

from .consumers import AdminConsumer, VisitorConsumer

websocket_urlpatterns = [
    re_path(r'^ws/chat/visitor/(?P<token>[0-9a-f-]{36})/$', VisitorConsumer.as_asgi()),
    re_path(r'^ws/chat/admin/$', AdminConsumer.as_asgi()),
]
