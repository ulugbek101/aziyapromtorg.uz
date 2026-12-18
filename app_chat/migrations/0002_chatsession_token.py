import uuid

from django.db import migrations, models


def fill_tokens(apps, schema_editor):
    ChatSession = apps.get_model('app_chat', 'ChatSession')
    for session in ChatSession.objects.all():
        session.token = uuid.uuid4()
        if not session.fullname:
            session.fullname = 'Посетитель'
        session.save(update_fields=['token', 'fullname'])


class Migration(migrations.Migration):

    dependencies = [
        ('app_chat', '0001_initial'),
    ]

    operations = [
        migrations.DeleteModel(
            name='UnreadMessage',
        ),
        migrations.AddField(
            model_name='chatsession',
            name='token',
            field=models.UUIDField(default=uuid.uuid4, editable=False, null=True, verbose_name='Токен'),
        ),
        migrations.RunPython(fill_tokens, migrations.RunPython.noop),
    ]
