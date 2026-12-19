"""Catalog models: companies, categories, products, services and feedback."""
import uuid
import re

from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from app_main.seo import localized_slug

User = get_user_model()


class CurrencyChoices(models.TextChoices):
    USD = "usd", "USD ($)"
    UZS = "uzs", "UZS (so'm)"


def get_product_upload_path(instance, filename):
    """
    Returns a unique upload path for a product photo under the company folder.

    Example:
        >>> get_product_upload_path(photo, 'rope.jpg')
        'AZIYA_PROM_TORG/products/439ab34c8f.jpg'
    """
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    company = re.sub(r'[^\w-]', '_', instance.product.company.name)
    return f"{company}/products/{filename}"


def get_service_upload_path(instance, filename):
    """
    Returns a unique upload path for a service photo under the company folder.

    Example:
        >>> get_service_upload_path(photo, 'crane.jpg')
        'AZIYA_PROM_TORG/products/439ab34c8f.jpg'
    """
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    company = re.sub(r'[^\w-]', '_', instance.service.company.name)
    return f"{company}/products/{filename}"


class Company(models.Model):
    """A company shown on the site: the main one (is_main_company) or a dealer owned by a user."""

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

    established_date = models.DateField(verbose_name=_('Дата основания'),
                                        help_text=_('Дата основания компании, например: 2019-11-04'))

    inn = models.CharField(max_length=20, verbose_name=_('ИНН'), help_text=_('ИНН компании'))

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

    def get_absolute_url(self):
        return reverse('dealer_detail', kwargs={'dealer_id': self.pk})

    class Meta:
        verbose_name = _('Компания')
        verbose_name_plural = _('Компании')

    def __str__(self):
        return self.name


class Certificate(models.Model):
    """A certificate image attached to a company."""

    company = models.ForeignKey(
        'Company',
        on_delete=models.CASCADE,
        related_name='certificates',
        verbose_name=_('Компания'),
        help_text=_('Укажите компанию, к которой относится данный сертификат'),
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


class FAQ(models.Model):
    """A question and answer shown in the FAQ section."""

    company = models.ForeignKey(
        to=Company,
        verbose_name=_('Компания'),
        help_text=_('Укажите, к какой компании относится данный вопрос'),
        on_delete=models.CASCADE,
    )
    question = models.CharField(
        max_length=250,
        verbose_name=_('Заголовок вопроса'),
        help_text=_('Краткий зашоловок вопросы, не более 250 символов'),
    )
    answer = models.TextField(
        verbose_name=_('Ответ'),
        help_text=_('Ответ на вопрос, ограничений на длину - нет'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.question} - {self.answer[:50]} {'...' if len(self.answer) > 50 else ''}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Часто задаваемый вопрос'
        verbose_name_plural = 'Часто задаваемые вопросы'


class DeliveryType(models.Model):
    """A delivery option that products can reference."""

    name = models.CharField(
        max_length=200,
        verbose_name=_('Доставщик'),
        help_text=_('Укажите тип доставки, или кто доставит'),
    )
    delivery_period_min = models.IntegerField(
        default=3,
        verbose_name=_('Срок минимальной доставки'),
        help_text=_('Укажите срок минимальной доставки (дни), например: 3'),
    )
    delivery_period_max = models.IntegerField(
        default=5,
        verbose_name=_('Срок максимальной доставки'),
        help_text=_('Укажите срок максимальной доставки (дни), например: 5'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Тип доставки'
        verbose_name_plural = 'Типы доставок'


class Category(models.Model):
    """A product category with a translated name and slug."""

    company = models.ForeignKey(
        to=Company,
        verbose_name=_('Компания'),
        help_text=_('Укажите, к какой компании относится данная категория'),
        on_delete=models.CASCADE,
        null=True
    )
    name = models.CharField(
        max_length=100,
        verbose_name=_('Название категории'),
        help_text=_('Полное название категории для продукта/товара, не более 100 символов'),
    )
    slug = models.SlugField(
        null=True,
        verbose_name=_('Название категории (для WEB адреса)'),
        help_text=_('Можете его не трогать, оно формируется автоматически')
    )
    image = models.ImageField(
        upload_to='categories',
        default='images/product-default.png',
        verbose_name=_('Фото'),
        help_text=_('Фотография для категории'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.name}"

    def get_absolute_url(self):
        return reverse('category_products', kwargs={'slug': localized_slug(self)})

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Product(models.Model):
    """A catalog product with price, discount, installment and delivery details."""

    company = models.ForeignKey(
        to=Company,
        verbose_name=_('Компания'),
        help_text=_('Укажите, к какой компании относится данный продукт/товар'),
        on_delete=models.CASCADE,
    )
    category = models.ForeignKey(
        to=Category,
        verbose_name=_('Категория'),
        help_text=_('Укажите, к какой категории относится данный продукт/товар'),
        on_delete=models.CASCADE,
    )
    name = models.CharField(
        max_length=250,
        verbose_name=_('Наименование продукта/товара'),
        help_text=_('Полное наименование продукта/товара, не более 250 символов'),
    )
    slug = models.SlugField(
        null=True,
        verbose_name=_('Наименование для продукта/товара (для WEB адреса)'),
        help_text=_('Можете его не трогать, оно формируется автоматически')
    )
    description = models.TextField(
        verbose_name=_('Описание продукта/товара'),
        help_text=_('Описание продукта/товара, ограничений на длину - нет'),
    )
    in_stock = models.IntegerField(
        verbose_name=_('В наличии'),
        help_text=_('Укажите, сколько имеется этого товара в наличии')
    )
    is_discounted = models.BooleanField(
        default=False,
        verbose_name=_('На скидке/акции'),
        help_text=_('Укажите, находится ли товар на скидке/акции, тогда будет показваться скидочная цена и '
                    'основная цена будет зачёркнута')
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name=_('Цена продукта/товара'),
        help_text=_('Цена продукта/товара, не более 12 цифр, например: 999999999999.00'),
    )
    discount_price = models.DecimalField(
        blank=True, null=True,
        max_digits=12,
        decimal_places=2,
        verbose_name=_('Скидочная цена продукта/товара'),
        help_text=_('Скидочная цена продукта/товара, не более 12 цифр, например: 999999999999.00'),
    )
    currency = models.CharField(
        max_length=3,
        choices=CurrencyChoices,
        default=CurrencyChoices.USD,
        verbose_name=_('Валюта'),
        help_text=_('Валюта, на котором продается товар'),
    )
    has_installment = models.BooleanField(
        default=False,
        verbose_name=_('Имеется ли рассрочка для этого продукта/товара'),
        help_text=_('Имеется ли рассрочка для этого продукт/товар')
    )
    installement_price = models.DecimalField(
        blank=True, null=True,
        max_digits=12,
        decimal_places=2,
        verbose_name=_('Цена рассрочки для продукта/товара за месяц'),
        help_text=_(
            'Цена рассрочки для продукта/товара, не более 12 цифр, только сумма, покажется как: 1 200 000 / мес'),
    )
    max_installment_period = models.IntegerField(
        blank=True, null=True,
        verbose_name=_('Период рассрочки для продукта/товара'),
        help_text=_('Период рассрочки для продукта/товара, на какой период товар отдатся в рассрочку, например 12, '
                    'покажется как 12 месяц'),
    )
    has_delivery = models.BooleanField(
        default=False,
        verbose_name=_('Имеется ли доставка для этого продукта/товара'),
        help_text=_('Укажите, можно ли доставить этот продукт/товар до двери/махали')
    )
    delivery_type = models.ForeignKey(
        to=DeliveryType,
        null=True, blank=True,
        on_delete=models.CASCADE,
        verbose_name=_('Тип доставки'),
        help_text=_('Укажите способ достакви')
    )
    delivery_free_range = models.IntegerField(
        blank=True, null=True,
        verbose_name=_('Расстояние до бесплатной доставки'),
        help_text=_('Укажите расстояние до бесплатной доставки для этого товара')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.company.name} - {self.name}"

    def get_absolute_url(self):
        return reverse('product', kwargs={'slug': localized_slug(self)})

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Продукт/товар'
        verbose_name_plural = 'Продукты/товары'


class ProductProperty(models.Model):
    """A key/value characteristic of a product, e.g. "Material: steel"."""

    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        verbose_name=_('Продукт/товар'),
        help_text=_('Укажите, к какому продукту/товару отноится даноое свойство'),
    )
    key = models.CharField(
        max_length=100,
        verbose_name=_('Характеристка'),
        help_text=_('Наименование характеристики, паример "Вес"'),
    )
    value = models.CharField(
        max_length=250,
        verbose_name=_('Значение'),
        help_text=_('Значение характеристики, паример "50кг"'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.product.name} - {self.key} - {self.value}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Свойство продукта/товара'
        verbose_name_plural = 'Свойство продукта/товара'
        constraints = [
            models.UniqueConstraint(fields=['product', 'key_en'], name='unique_product_property_en'),
            models.UniqueConstraint(fields=['product', 'key_ru'], name='unique_product_property_ru')
        ]


class ProductPhoto(models.Model):
    """A photo of a product; the first one is the thumbnail."""

    product = models.ForeignKey(
        to=Product,
        verbose_name=_('Продукт'),
        help_text=_('Укажите, к какому продукту относится данное фото'),
        on_delete=models.CASCADE,
    )
    image = models.ImageField(
        upload_to=get_product_upload_path,
        default='product-default.png',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.product.company.name}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Фото продукта/товара'
        verbose_name_plural = 'Фото продукта/товара'


class ProductFeedback(models.Model):
    """A visitor review for a product, published once is_checked is set."""

    product = models.ForeignKey(
        to=Product,
        verbose_name=_('Продукт'),
        help_text=_('Укажите, к какому продукту относится данный отзыв'),
        on_delete=models.CASCADE,
    )
    fullname = models.CharField(
        max_length=250,
        verbose_name=_('ФИО'),
        help_text=_('Полное имя человека, оставивший отзыв, не более 250 символов'),
    )
    text = models.TextField(
        verbose_name=_('Текст отзыва'),
        help_text=_('Текст отзыва, ограничений на длину - нет'),
    )
    is_checked = models.BooleanField(
        default=False,
        verbose_name=_('Видимость'),
        help_text=_('Укажите статус публикации, после публикации оно станет видным для всех, если хотите '
                    'убрать отзыв - вместо того, что бы удалить отзыв, просто отключите эту галочку')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.fullname} - {self.created_at}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Отзыв для продукта'
        verbose_name_plural = 'Отзывы для продукта'


class CompanyFeedback(models.Model):
    """A visitor review for a company, published once is_checked is set."""

    company = models.ForeignKey(
        to=Company,
        verbose_name=_('Компания'),
        help_text=_('Укажите, к какой компании относится данный отзыв'),
        on_delete=models.CASCADE,
    )
    fullname = models.CharField(
        max_length=250,
        verbose_name=_('ФИО'),
        help_text=_('Полное имя человека, оставивший отзыв, не более 250 символов'),
    )
    text = models.TextField(
        verbose_name=_('Текст отзыва'),
        help_text=_('Текст отзыва, ограничений на длину - нет'),
    )
    is_checked = models.BooleanField(
        default=False,
        verbose_name=_('Видимость'),
        help_text=_('Укажите статус публикации, после публикации оно станет видным для всех, если хотите '
                    'убрать отзыв - вместо того, что бы удалить отзыв, просто отключите эту галочку')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.fullname} - {self.created_at}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Отзыв для компании'
        verbose_name_plural = 'Отзывы для компании'


class Service(models.Model):
    """A service offered by a company, shown on the services pages."""

    company = models.ForeignKey(
        'Company',
        on_delete=models.CASCADE,
        verbose_name=_('Компания'),
        help_text=_('Укажите, к какой компании относится данная услуга'),
    )
    name = models.CharField(
        max_length=250,
        verbose_name=_('Название услуги'),
        help_text=_('Полное наименование услуги, не более 250 символов'),
    )
    slug = models.SlugField(
        verbose_name=_('Название для интернет адреса (для WEB адреса)'),
        help_text=_('Можете его не трогать, оно формируется автоматически')
    )
    description = models.TextField(
        verbose_name=_('Подробное описание услуги'),
        help_text=_('Опишите, что вы предлагаете, ограничение на длину текста - нет'),
    )
    price = models.DecimalField(
        null=True, blank=True,
        max_digits=12,
        decimal_places=2,
        verbose_name=_('Цена услуги'),
        help_text=_('Цена услуги, не более 12 цифр, например: 999999999999.00, оставьте пустой если хотите '
                    'показать текст "Обговаривается" на странице услуги'),
    )
    currency = models.CharField(
        max_length=3,
        choices=CurrencyChoices,
        default=CurrencyChoices.USD,
        verbose_name=_('Валюта'),
        help_text=_('Валюта, на котором будет оказваться услуга'),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.name} - {self.description}"

    def get_absolute_url(self):
        return reverse('service_detail', kwargs={'slug': localized_slug(self)})

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'


class ServicePhoto(models.Model):
    """A photo of a service; the first one is the thumbnail."""

    service = models.ForeignKey(
        to=Service,
        verbose_name=_('Тип сервиса'),
        help_text=_('Укажите, к какому сервису относится данное фото'),
        on_delete=models.CASCADE,
    )
    image = models.ImageField(
        upload_to=get_service_upload_path,
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Время создания'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Время обновления'))

    def __str__(self):
        return f"{self.service.name}"

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Фото услуги'
        verbose_name_plural = 'Фото услуги'
