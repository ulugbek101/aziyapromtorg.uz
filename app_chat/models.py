from django.db import models


class ChatSession(models.Model):
    ip = models.GenericIPAddressField(
        verbose_name="IP адрес",
        blank=True,
        null=True
    )
    fullname = models.CharField(
        verbose_name="Полное имя",
        max_length=100,
        blank=True, null=True
    )
    last_online = models.DateTimeField(
        verbose_name="Время последнего захода",
        blank=True, null=True
    )
    created = models.DateTimeField(
        verbose_name="Время создания",
        auto_now_add=True
    )

    def __str__(self):
        return self.ip

    class Meta:
        ordering = ["created"]
        verbose_name = "Сессия"
        verbose_name_plural = "Сессии"


class ChatMessage(models.Model):
    session = models.ForeignKey(
        to=ChatSession,
        on_delete=models.CASCADE,
        verbose_name="Сессия"
    )
    sender = models.CharField(
        verbose_name="Отправитель",
        max_length=50
    )
    content = models.TextField(
        verbose_name="Сообщение"
    )
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")
    created = models.DateTimeField(
        verbose_name="Время создания",
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.sender} - {self.content} - {self.created} - {self.is_read}"

    class Meta:
        ordering = ["created"]
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class UnreadMessage(models.Model):
    session = models.ForeignKey(to=ChatSession, on_delete=models.CASCADE, related_name='unread_messages')
    message = models.ForeignKey(to=ChatMessage, on_delete=models.CASCADE)

