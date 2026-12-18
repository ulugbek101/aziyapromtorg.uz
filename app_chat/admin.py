"""Admin for chat sessions and messages, visible to superusers only."""
from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from app_chat.models import ChatMessage, ChatSession


class ChatMessageInline(TabularInline):
    model = ChatMessage
    extra = 0
    fields = ('sender_type', 'admin', 'content', 'is_read', 'created')
    readonly_fields = ('created',)
    classes = ['collapse']


@admin.register(ChatSession)
class ChatSessionAdmin(ModelAdmin):
    """Read-mostly view of sessions with their messages inline."""

    inlines = [ChatMessageInline]
    list_display = ('fullname', 'status', 'admin', 'queued_at', 'assigned_at', 'closed_at', 'last_online')
    list_filter = ('status', 'admin', 'created')
    search_fields = ('fullname', 'token')
    readonly_fields = ('token', 'created', 'updated')
    ordering = ('-updated',)

    def has_module_permission(self, request):
        return request.user.is_superuser


@admin.register(ChatMessage)
class ChatMessageAdmin(ModelAdmin):
    """Flat list of all chat messages for search and moderation."""

    list_display = ('session', 'sender_type', 'admin', 'is_read', 'created')
    list_filter = ('sender_type', 'is_read', 'created')
    search_fields = ('content', 'session__fullname')
    ordering = ('-created',)

    def has_module_permission(self, request):
        return request.user.is_superuser
