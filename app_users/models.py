"""User model."""
from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUserModel(AbstractUser):
    """Site user; `is_dealer` marks dealers, who manage their own company in the admin."""

    is_dealer = models.BooleanField(default=False, verbose_name='Статус дилера',
                                    help_text='Является ли пользователь дилером')
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username}" if self.username else 'Неизвестный пользователь'

    class Meta:
        ordering = ['created']
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
