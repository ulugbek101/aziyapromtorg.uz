"""Live chat models."""
import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class ChatSession(models.Model):
    """One visitor conversation, identified by a token stored in the visitor browser."""

    class Status(models.TextChoices):
        NEW = 'new', _('Без обращения')
        WAITING = 'waiting', _('В очереди')
        ACTIVE = 'active', _('В работе')
        CLOSED = 'closed', _('Завершён')

    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name=_('Токен'))
    fullname = models.CharField(max_length=100, verbose_name=_('Полное имя'))
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW, verbose_name=_('Статус'))
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='chat_sessions',
        verbose_name=_('Админ'),
    )
    queued_at = models.DateTimeField(null=True, blank=True, verbose_name=_('В очереди с'))
    assigned_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Назначен'))
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Завершён'))
    last_online = models.DateTimeField(null=True, blank=True, verbose_name=_('Время последнего захода'))
    created = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.fullname} ({self.get_status_display()})"

    class Meta:
        ordering = ['created']
        verbose_name = _('Сессия чата')
        verbose_name_plural = _('Сессии чата')


class ChatMessage(models.Model):
    """A single message in a chat session from the visitor, an admin or the system."""

    class Sender(models.TextChoices):
        VISITOR = 'visitor', _('Посетитель')
        ADMIN = 'admin', _('Админ')
        SYSTEM = 'system', _('Система')

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('Сессия'),
    )
    sender_type = models.CharField(max_length=10, choices=Sender.choices, verbose_name=_('Отправитель'))
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='chat_messages',
        verbose_name=_('Админ'),
    )
    content = models.TextField(verbose_name=_('Сообщение'))
    is_read = models.BooleanField(default=False, verbose_name=_('Прочитано'))
    created = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))

    def __str__(self):
        return f"{self.get_sender_type_display()}: {self.content[:50]}"

    class Meta:
        ordering = ['created']
        verbose_name = _('Сообщение')
        verbose_name_plural = _('Сообщения')
