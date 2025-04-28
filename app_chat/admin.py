from django.contrib import admin
from unfold.admin import ModelAdmin

from app_chat.models import ChatSession, ChatMessage


@admin.register(ChatSession)
class ChatSessionAdmin(ModelAdmin):
    ...


@admin.register(ChatMessage)
class ChatSessionAdmin(ModelAdmin):
    ...
