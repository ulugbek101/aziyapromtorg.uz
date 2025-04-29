from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Company(models.Model):
    owner = models.ForeignKey(
        to=User,
        null=True,  # TODO: Remove this line
        on_delete=models.CASCADE,
        verbose_name=_('Дилер'),
        help_text=_('Владелец компании')
    )

    class WorkDays(models.TextChoices):
        MON_FRI = 'Пн-Пт', _('Понедельник - Пятница')
        MON_SAT = 'Пн-Сб', _('Понедельник - Суббота')
        MON_SUN = 'Пн-Вс', _('Понедельник - Воскресенье')

    name = models.CharField(
        max_length=100,
        verbose_name=_('Название компании'),
        help_text=_('Например "Murad Buildings"')
    )

    short_description = models.CharField(
        max_length=255,
        verbose_name=_('Краткое описание'),
        help_text=_('Краткое описание компании')
    )

    phone_number = models.CharField(
        max_length=20,
        verbose_name=_('Номер телефона'),
        help_text=_('Рабочий номер телефона')
    )

    work_days = models.CharField(
        max_length=5,
        choices=WorkDays.choices,
        verbose_name=_('Рабочие дни'),
        help_text=_('Выберите рабочие дни')
    )

    work_start_time = models.TimeField(
        verbose_name=_('Начало рабочего дня'),
        help_text=_('Например 09:00')
    )

    work_end_time = models.TimeField(
        verbose_name=_('Конец рабочего дня'),
        help_text=_('Например 18:00')
    )

    telegram = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Телеграм страница, аккаунт или канал'),
        help_text=_('Ссылка или имя пользователя в Telegram')
    )

    instagram = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Инстаграм аккаунт'),
        help_text=_('Имя пользователя или ссылка на Instagram')
    )

    whatsapp = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Whatsapp аккаунт'),
        help_text=_('Номер телефона для Whatsapp')
    )

    description_1 = models.TextField(
        blank=True,
        verbose_name=_('Описание 1'),
        help_text=_('Дополнительное описание компании')
    )

    description_2 = models.TextField(
        blank=True,
        verbose_name=_('Описание 2'),
        help_text=_('Дополнительное описание компании')
    )

    description_3 = models.TextField(
        blank=True,
        verbose_name=_('Описание 3'),
        help_text=_('Дополнительное описание компании')
    )
    is_employee_study = models.BooleanField(
        default=False,
        verbose_name=_('Обучение персонала'),
        help_text=_('Имеется ли возможность обучения персонала после оказания ваших услуг клиенту')
    )
    employee_study_description = models.TextField(
        blank=True,
        verbose_name=_('Описание обучения'),
        help_text=_('Напишите кратко о том, как вы обучите персонал и за какое время')
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Создано'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Обновлено'))

    class Meta:
        verbose_name = _('Компания')
        verbose_name_plural = _('Компании')

    def __str__(self):
        return self.name


class Certificate(models.Model):
    company = models.ForeignKey(
        'Company',
        on_delete=models.CASCADE,
        related_name='certificates',
        verbose_name=_('Компания')
    )
    image = models.ImageField(
        upload_to='certificates/',
        verbose_name=_('Изображение сертификата'),
        help_text=_('Загрузите изображение сертификата')
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Создано'))

    class Meta:
        verbose_name = _('Сертификат')
        verbose_name_plural = _('Сертификаты')

    def __str__(self):
        return f"Сертификат {self.company.name}"
