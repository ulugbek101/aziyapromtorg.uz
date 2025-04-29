from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Company(models.Model):
    class WorkDays(models.TextChoices):
        MON_FRI = 'Пн-Пт', _('Понедельник - Пятница')
        MON_SAT = 'Пн-Сб', _('Понедельник - Суббота')
        MON_SUN = 'Пн-Вс', _('Понедельник - Воскресенье')

    owner = models.OneToOneField(
        to=User,
        on_delete=models.CASCADE,
        verbose_name=_('Дилер'),
        help_text=_('Владелец компании')
    )

    name = models.CharField(
        max_length=20,
        verbose_name=_('Название компании'),
        help_text=_('Например "Murad Buildings", не более чем 20 символов')
    )

    email = models.EmailField(
        max_length=100,
        verbose_name=_('Электронная почта'),
        help_text=_('Корпоративная почта компании, не более чем 100 символов'),
    )

    short_description = models.CharField(
        max_length=50,
        verbose_name=_('Краткое описание'),
        help_text=_('Краткое описание компании, не более чем 50 символов'),
    )

    logo = models.ImageField(upload_to='companies/', verbose_name=_('Логотип'), help_text=_('Логотип компании'))

    established_date = models.DateField(verbose_name=_('Дата основания'), help_text=_('Дата основания компании, например: 2019-11-04'))

    inn = models.IntegerField(verbose_name=_('ИНН'), help_text=_('ИНН компании, например: 123456789098'))

    address = models.CharField(
        max_length=255,
        verbose_name=_('Адрес'),
        help_text=_('Адрес компании или офиса, не более чем 255 символов'),
    )

    phone_number = models.CharField(
        max_length=13,
        verbose_name=_('Номер телефона'),
        help_text=_('Рабочий номер телефона, например: +998996937308, не более чем 13 символов'),
    )

    work_days = models.CharField(
        max_length=5,
        choices=WorkDays.choices,
        verbose_name=_('Рабочие дни'),
        help_text=_('Выберите рабочие дни'),
    )

    work_start_time = models.TimeField(
        verbose_name=_('Начало рабочего дня'),
        help_text=_('Начало рабочего дня компании, например 09:00')
    )

    work_end_time = models.TimeField(
        verbose_name=_('Конец рабочего дня'),
        help_text=_('Конец рабочего дня, например 18:00')
    )

    telegram = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Телеграм страница, аккаунт или канал'),
        help_text=_('Ссылка или имя пользователя в Telegram, например: https://t.me/thedevu101')
    )

    instagram = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Инстаграм аккаунт'),
        help_text=_('Имя пользователя или ссылка на Instagram, например: https://www.instagram.com/the.dev.u')
    )

    whatsapp = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Whatsapp аккаунт'),
        help_text=_('Аккаунт Whatsapp, https://wa.me/+998996937308')
    )

    description_1 = models.TextField(
        blank=True,
        verbose_name=_('Описание 1'),
        help_text=_('Дополнительное описание компании, это будет показано в шапке главной страницы')
    )

    description_2 = models.TextField(
        blank=True,
        verbose_name=_('Описание 2'),
        help_text=_('Дополнительное описание компании, это будет показано в первой части основного описания компании '
                    'в разделе "Немного о нас"')
    )

    description_3 = models.TextField(
        blank=True,
        verbose_name=_('Описание 3'),
        help_text=_('Дополнительное описание компании, это будет показано во второй части основного описания '
                    'компании в разделе "Немного о нас"')
    )

    is_main_company = models.BooleanField(
        default=False,
        verbose_name=_('Основная компания (НЕ ДИЛЕР)'),
        help_text=_('Ставьте галочку только в том случае, если эта компания - главная, НЕ ДИЛЕР !'),
    )

    is_employee_study = models.BooleanField(
        default=False,
        verbose_name=_('Обучение персонала'),
        help_text=_('Имеется ли возможность обучения персонала после оказания ваших услуг клиенту, эта возможность '
                    'покажется на сайте для клиентов')
    )

    employee_study_description = models.TextField(
        max_length=100,
        blank=True,
        verbose_name=_('Описание обучения'),
        help_text=_('Напишите кратко о том, как вы обучите персонал и за какое время, не более чем 100 символов, '
                    'оно покажется только если включена опция "Обучение персонала"')
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    @property
    def formatted_phone_number(self):
        return (f"{self.phone_number[:4]} ({self.phone_number[4:6]}) {self.phone_number[6:9]}-"
                f"{self.phone_number[9:11]}-{self.phone_number[11:]}")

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

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    class Meta:
        verbose_name = _('Сертификат')
        verbose_name_plural = _('Сертификаты')

    def __str__(self):
        return f"Сертификат компании {self.company.name}"
