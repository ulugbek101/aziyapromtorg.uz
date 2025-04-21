from django.contrib import admin

from app_chat.models import ChatSession, ChatMessage

admin.site.register(ChatSession)
admin.site.register(ChatMessage)
