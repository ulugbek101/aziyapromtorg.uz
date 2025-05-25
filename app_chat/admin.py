from django.contrib import admin
from unfold.admin import ModelAdmin

from app_chat.models import ChatSession, ChatMessage


@admin.register(ChatSession)
class ChatSessionAdmin(ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(ChatMessage)
class ChatSessionAdmin(ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser
