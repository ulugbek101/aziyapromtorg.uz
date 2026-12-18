import uuid

import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('app_chat', '0002_chatsession_token'),
    ]

    operations = [
        migrations.AlterField(
            model_name='chatsession',
            name='token',
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name='Токен'),
        ),
        migrations.AlterField(
            model_name='chatsession',
            name='fullname',
            field=models.CharField(max_length=100, verbose_name='Полное имя'),
        ),
        migrations.RemoveField(
            model_name='chatsession',
            name='ip',
        ),
        migrations.AddField(
            model_name='chatsession',
            name='status',
            field=models.CharField(
                choices=[('new', 'Без обращения'), ('waiting', 'В очереди'), ('active', 'В работе'),
                         ('closed', 'Завершён')],
                default='new', max_length=10, verbose_name='Статус',
            ),
        ),
        migrations.AddField(
            model_name='chatsession',
            name='admin',
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name='chat_sessions', to=settings.AUTH_USER_MODEL, verbose_name='Админ',
            ),
        ),
        migrations.AddField(
            model_name='chatsession',
            name='queued_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='В очереди с'),
        ),
        migrations.AddField(
            model_name='chatsession',
            name='assigned_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Назначен'),
        ),
        migrations.AddField(
            model_name='chatsession',
            name='closed_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Завершён'),
        ),
        migrations.AddField(
            model_name='chatsession',
            name='updated',
            field=models.DateTimeField(auto_now=True, default=django.utils.timezone.now, verbose_name='Время обновления'),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name='chatsession',
            options={'ordering': ['created'], 'verbose_name': 'Сессия чата', 'verbose_name_plural': 'Сессии чата'},
        ),
        migrations.RemoveField(
            model_name='chatmessage',
            name='sender',
        ),
        migrations.AddField(
            model_name='chatmessage',
            name='sender_type',
            field=models.CharField(
                choices=[('visitor', 'Посетитель'), ('admin', 'Админ'), ('system', 'Система')],
                default='visitor', max_length=10, verbose_name='Отправитель',
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='chatmessage',
            name='admin',
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name='chat_messages', to=settings.AUTH_USER_MODEL, verbose_name='Админ',
            ),
        ),
        migrations.AlterField(
            model_name='chatmessage',
            name='session',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE, related_name='messages',
                to='app_chat.chatsession', verbose_name='Сессия',
            ),
        ),
        migrations.AlterModelOptions(
            name='chatmessage',
            options={'ordering': ['created'], 'verbose_name': 'Сообщение', 'verbose_name_plural': 'Сообщения'},
        ),
    ]
