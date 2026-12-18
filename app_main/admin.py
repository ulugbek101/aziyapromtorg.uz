"""Admin for the catalog, company data and feedback; dealers only see their own company's records."""
from django.contrib import admin, messages
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    Category, Certificate, Company, CompanyFeedback, DeliveryType, FAQ, Product, ProductFeedback, ProductPhoto,
    ProductProperty, Service, ServicePhoto,
)


def user_company(request):
    """Returns the company owned by the current user, or None for users without one."""
    return getattr(request.user, 'company', None)


class CompanyScopedAdmin(ModelAdmin):
    """
    Base admin that limits dealers to records of their own company.

    Superusers see and edit everything; a dealer without a company sees an empty list and cannot add;
    staff who are not dealers (chat operators) see every company's records but cannot add.
    `company_lookup` is the ORM path from the model to its company.

    Example:
        >>> class FAQAdmin(CompanyScopedAdmin):
        ...     company_lookup = 'company'
    """

    company_lookup = 'company'
    no_company_message = _('Раздел недоступен, пока у вас нет компании')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        company = user_company(request)
        if company is None:
            if not request.user.is_dealer:
                return qs
            messages.error(request, self.no_company_message)
            return qs.none()
        return qs.filter(**{self.company_lookup: company})

    def has_add_permission(self, request):
        if request.user.is_superuser:
            return super().has_add_permission(request)
        return user_company(request) is not None and super().has_add_permission(request)

    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser and self.company_lookup == 'company':
            return ('company',)
        return super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not obj.pk and self.company_lookup == 'company':
            obj.company = user_company(request)
        super().save_model(request, obj, form, change)

    def without_company_field(self, request, fields):
        """Drops the company field from `fields` for dealers, who cannot pick another company."""
        if request.user.is_superuser:
            return list(fields)
        return [name for name in fields if name != 'company']


class CertificateInline(TabularInline):
    model = Certificate
    extra = 1
    fields = ('image',)
    verbose_name = _('Сертификат')
    verbose_name_plural = _('Сертификаты')
    classes = ['collapse']


class ProductPropertyInline(TabularInline):
    model = ProductProperty
    extra = 1
    fields = ('key_en', 'key_ru', 'key_uz', 'value_en', 'value_ru', 'value_uz')
    verbose_name = _('Свойство продукта')
    verbose_name_plural = _('Свойства продукта')
    classes = ['collapse']


class ProductPhotoInline(TabularInline):
    model = ProductPhoto
    extra = 1
    fields = ('image',)
    verbose_name = _('Фото продукта')
    verbose_name_plural = _('Фото продукта')
    classes = ['collapse']


class ServicePhotoInline(TabularInline):
    model = ServicePhoto
    extra = 1
    fields = ('image',)
    verbose_name = _('Фото услуги')
    verbose_name_plural = _('Фото услуг')
    classes = ['collapse']


@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    """Company profile; a dealer edits only the company they own."""

    autocomplete_fields = ['owner']
    inlines = [CertificateInline]
    ordering = ('name', 'created_at')
    list_filter = ('created_at', 'updated_at')
    list_per_page = 50
    search_fields = ('name', 'phone_number', 'email', 'short_description')

    def get_list_display(self, request):
        if request.user.is_superuser:
            return ['name', 'owner', 'created_at', 'updated_at']
        return ['name', 'created_at', 'updated_at']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(owner=request.user)

    def get_fieldsets(self, request, obj=None):
        main_fields = [
            'owner', 'name', 'email', 'is_main_company', 'address_en', 'address_ru', 'address_uz',
            'short_description_en', 'short_description_ru', 'short_description_uz', 'logo', 'established_date',
            'inn', 'phone_number', 'work_days',
        ]
        if not request.user.is_superuser:
            main_fields = [name for name in main_fields if name not in ('owner', 'is_main_company')]
        return [
            (None, {'fields': main_fields}),
            (_('Время'), {'fields': ('work_start_time', 'work_end_time')}),
            (_('Соц. сети'), {'fields': ('telegram', 'instagram', 'whatsapp')}),
            (_('Доп. информация'), {'fields': (
                'description_1_en', 'description_1_ru', 'description_1_uz',
                'description_2_en', 'description_2_ru', 'description_2_uz',
                'description_3_en', 'description_3_ru', 'description_3_uz',
            )}),
            (_('Обучение персонала'), {'fields': (
                'is_employee_study', 'employee_study_description_en', 'employee_study_description_ru',
                'employee_study_description_uz',
            )}),
        ]


@admin.register(Category)
class CategoryAdmin(CompanyScopedAdmin):
    """Product categories with auto-filled slugs for every language."""

    prepopulated_fields = {'slug_en': ('name_ru',), 'slug_ru': ('name_ru',), 'slug_uz': ('name_ru',)}
    search_fields = ('name_en', 'name_ru', 'name_uz')
    ordering = ('created_at', 'name_en', 'name_ru')
    autocomplete_fields = ('company',)

    def get_list_display(self, request):
        return self.without_company_field(request, ['name', 'company', 'created_at', 'updated_at'])

    def get_list_filter(self, request):
        return self.without_company_field(request, ['company', 'created_at', 'updated_at'])

    def get_fieldsets(self, request, obj=None):
        fields = ['company', 'name_en', 'name_ru', 'name_uz', 'image', 'slug_en', 'slug_ru', 'slug_uz']
        return [(_('Основная информация'), {'fields': self.without_company_field(request, fields)})]


@admin.register(Product)
class ProductAdmin(CompanyScopedAdmin):
    """Products with properties and photos as inlines."""

    company_lookup = 'company'
    inlines = [ProductPropertyInline, ProductPhotoInline]
    autocomplete_fields = ('company', 'category')
    prepopulated_fields = {'slug_en': ('name_ru',), 'slug_ru': ('name_ru',), 'slug_uz': ('name_ru',)}
    list_display = ('name', 'get_image', 'category', 'in_stock', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('created_at',)
    list_filter = ('category', 'created_at', 'updated_at')

    @admin.display(description=_('Изображение'))
    def get_image(self, obj):
        photo = obj.productphoto_set.first()
        if photo and photo.image:
            return format_html('<img src="{}" style="height: 60px; border-radius: 6px;"/>', photo.image.url)
        return '-'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category').prefetch_related('productphoto_set')

    def get_fieldsets(self, request, obj=None):
        main_fields = [
            'company', 'category', 'name_en', 'name_ru', 'name_uz', 'slug_en', 'slug_ru', 'slug_uz',
            'description_en', 'description_ru', 'description_uz',
        ]
        return [
            (_('Основная информация о продукте'), {'fields': self.without_company_field(request, main_fields)}),
            (_('Цена'), {'fields': ('price', 'currency', 'is_discounted', 'discount_price')}),
            (_('Рассрочка'), {'fields': ('has_installment', 'installement_price', 'max_installment_period')}),
            (_('Доставка'), {'fields': ('has_delivery', 'delivery_type', 'delivery_free_range')}),
            (_('Детали'), {'fields': ('in_stock',)}),
        ]


@admin.register(ProductFeedback)
class ProductFeedbackAdmin(CompanyScopedAdmin):
    """Feedback left for a product; scoped through the product's company."""

    company_lookup = 'product__company'
    autocomplete_fields = ('product',)
    list_display = ('product', 'fullname', 'created_at')
    search_fields = ('product__name', 'fullname', 'text')
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')


@admin.register(FAQ)
class FAQAdmin(CompanyScopedAdmin):
    """Questions shown on the FAQ page."""

    autocomplete_fields = ('company',)
    list_display = ('question', 'created_at')
    search_fields = ('question', 'answer')
    list_filter = ('created_at', 'updated_at')


@admin.register(DeliveryType)
class DeliveryTypeAdmin(ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    list_filter = ('created_at', 'updated_at')


@admin.register(CompanyFeedback)
class CompanyFeedbackAdmin(CompanyScopedAdmin):
    """Reviews left on the site; `is_checked` publishes a review."""

    autocomplete_fields = ('company',)
    list_display = ('fullname', 'company', 'is_checked', 'created_at')
    list_editable = ('is_checked',)
    search_fields = ('company__name', 'fullname', 'text')
    ordering = ('-created_at',)
    list_filter = ('is_checked', 'created_at', 'updated_at')


@admin.register(Service)
class ServiceAdmin(CompanyScopedAdmin):
    """Services with photos as an inline."""

    inlines = [ServicePhotoInline]
    prepopulated_fields = {'slug_en': ('name_ru',), 'slug_ru': ('name_ru',), 'slug_uz': ('name_ru',)}
    autocomplete_fields = ('company',)
    list_display = ('name', 'get_company_name', 'price', 'currency', 'created_at')
    search_fields = ('company__name', 'name_en', 'name_ru', 'name_uz', 'description_en', 'description_ru')
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    @admin.display(description=_('Компания'), ordering='company__name')
    def get_company_name(self, obj):
        return obj.company.name

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('company')

    def get_fieldsets(self, request, obj=None):
        fields = [
            'company', 'price', 'currency', 'name_en', 'name_ru', 'name_uz', 'slug_en', 'slug_ru', 'slug_uz',
            'description_en', 'description_ru', 'description_uz',
        ]
        return [(_('Основная информация'), {'fields': self.without_company_field(request, fields)})]
