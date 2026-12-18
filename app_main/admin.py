from django.contrib import admin
from django.contrib import messages
from django.http import HttpRequest
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline
from unfold.typing import FieldsetsType

from .forms import CustomCompanyCreateForm
from .models import Company, Certificate, Product, ProductFeedback, ProductPhoto, ProductProperty, FAQ, DeliveryType, \
    CompanyFeedback, Category, ServicePhoto, Service


class CertificateInline(TabularInline):
    model = Certificate
    extra = 1  # Displaying 1 empty form for certificates
    fields = ('image',)  # Only image field
    verbose_name = _('Сертификат')
    verbose_name_plural = _('Сертификаты')
    classes = ['collapse']  # Add styles if you're using Unfold


@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    autocomplete_fields = ['owner']
    form = CustomCompanyCreateForm
    inlines = [CertificateInline]
    ordering = ('name', 'created_at')
    list_filter = ('created_at', 'updated_at')
    list_per_page = 50
    search_fields = ('name', 'phone_number', 'email', 'short_description')

    def get_list_display(self, request):
        fields = ['name', 'owner', 'created_at', 'updated_at']
        if not request.user.is_superuser and 'owner' in fields:
            fields.remove('owner')
        return fields

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(owner=request.user)

    def get_fieldsets(self, request: HttpRequest, obj=None) -> FieldsetsType:
        main_fields = [
            'owner', 'name', 'email', 'is_main_company', 'address_en', 'address_ru', 'short_description_en',
            'short_description_ru', 'logo', 'established_date', 'inn', 'phone_number', 'work_days'
        ]

        if not request.user.is_superuser:
            for field in ['owner', 'is_main_company']:
                if field in main_fields:
                    main_fields.remove(field)

        fields = [
            (None, {'fields': main_fields}),
            (_('Время'), {'fields': ('work_start_time', 'work_end_time')}),
            (_('Соц. сети'), {'fields': ('telegram', 'instagram', 'whatsapp')}),
            (_('Доп. информация'), {
                'fields': (
                    'description_1_en', 'description_1_ru',
                    'description_2_en', 'description_2_ru',
                    'description_3_en', 'description_3_ru'
                )
            }),
            (_('Обучение персонала'), {
                'fields': ('is_employee_study', 'employee_study_description_en', 'employee_study_description_ru')
            }),
        ]
        return fields


class ProductPropertyInline(TabularInline):
    model = ProductProperty
    extra = 1
    fields = ('key_en', 'key_ru', 'value_en', 'value_ru')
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


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    prepopulated_fields = {
        'slug_en': ('name_ru',),
        'slug_ru': ('name_ru',),
        'slug_uz': ('name_ru',),
    }
    search_fields = ('name_en', 'name_ru')
    ordering = ('created_at', 'name_en', 'name_ru')
    autocomplete_fields = ('company',)

    def get_list_display(self, request):
        fields = ['name', 'company', 'created_at', 'updated_at']
        if not request.user.is_superuser and 'company' in fields:
            fields.remove('company')
        return fields

    def get_list_filter(self, request):
        fields = ['name', 'name_en', 'name_ru', 'company', 'created_at', 'updated_at']
        if not request.user.is_superuser and 'company' in fields:
            fields.remove('company')
        return fields

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        try:
            return qs.filter(company=request.user.company)
        except AttributeError:
            messages.error(request, _("You cannot access categories without being assigned to a company."))
            return qs.none()

    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser:
            return ('company',)
        return super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not obj.pk:
            obj.company = request.user.company
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        try:
            return bool(request.user.company) and super().has_add_permission(request)
        except AttributeError:
            return False

    def get_fieldsets(self, request, obj=None):
        main_fields = ['company', 'name_en', 'name_ru', 'image', 'slug_en', 'slug_ru', 'slug_uz']
        if not request.user.is_superuser and 'company' in main_fields:
            main_fields.remove('company')

        return [
            (_('Основная информация'), {
                'fields': main_fields
            }),
        ]


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    inlines = [ProductPropertyInline, ProductPhotoInline]
    autocomplete_fields = ('company', 'category')
    prepopulated_fields = {
        'slug_en': ('name_ru',),
        'slug_ru': ('name_ru',),
        'slug_uz': ('name_ru',),
    }
    list_display = ('name', 'get_image', 'created_at')
    search_fields = ('name',)
    ordering = ('created_at',)
    list_filter = ('created_at', 'updated_at')

    def get_image(self, obj):
        image_obj = obj.productphoto_set.first()
        if image_obj and image_obj.image:
            return format_html(f'<img src="{image_obj.image.url}" style="height: 80px;"/>', )
        else:
            return "-"

    get_image.short_description = _('Изображение')

    def get_queryset(self, request):
        qs = super().get_queryset(request).prefetch_related('productphoto_set')
        if request.user.is_superuser:
            return qs
        try:
            return qs.filter(category__company=request.user.company)
        except:
            messages.error(request, _("Вы не можете добавлять продукт, пока у вас нету компании"))
            return qs.none()

    def get_fieldsets(self, request: HttpRequest, obj=None) -> FieldsetsType:
        main_fields = ['company', 'category', 'name_en', 'name_ru', 'slug_en', 'slug_ru', 'slug_uz', 'description_en',
                       'description_ru']

        if not request.user.is_superuser:
            main_fields.remove('company')

        fields = [
            (_('Основная информация о продукте'), {
                'fields': main_fields,
            }),
            (_('Цена'), {
                'fields': ('price', 'currency', 'is_discounted', 'discount_price'),
            }),
            (_('Рассрочка'), {
                'fields': ('has_installment', 'installement_price', 'max_installment_period')
            }),
            (_('Доставка'), {
                'fields': ('has_delivery', 'delivery_type', 'delivery_free_range')
            }),
            (_('Детали'), {
                'fields': ('in_stock',),
            }),
        ]
        return fields

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not obj.pk:
            obj.company = request.user.company

        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        try:
            company = request.user.company
            return super().has_add_permission(request)
        except:
            return False


@admin.register(ProductFeedback)
class ProductFeedbackAdmin(ModelAdmin):
    autocomplete_fields = ('product',)
    list_display = ('product', 'created_at')
    search_fields = ('product__name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    def has_add_permission(self, request):
        try:
            company = request.user.company
            if company.product_set.count() == 0:
                # messages.warning(request, _("У вас нет продуктов для добавления отзыва"))
                return False
            return True
        except:
            return False


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    autocomplete_fields = ('company',)
    list_display = ('question',)
    search_fields = ('question', 'answer')
    list_filter = ('created_at', 'updated_at')

    def has_add_permission(self, request):
        try:
            company = request.user.company
            return super().has_add_permission(request)
        except:
            return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        if request.user.is_superuser:
            return qs

        try:
            return qs.filter(company=request.user.company)
        except:
            messages.error(request, _("Вы не можете добавить часто задаваемы вопрос, пока у вас нет компании"))
            return qs.none()


@admin.register(DeliveryType)
class DeliveryTypeAdmin(ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    list_filter = ('created_at', 'updated_at')


@admin.register(CompanyFeedback)
class CompanyFeedbackAdmin(ModelAdmin):
    autocomplete_fields = ('company',)
    list_display = ('company', 'is_checked', 'created_at')
    search_fields = ('company__name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    def has_add_permission(self, request):
        try:
            company = request.user.company
            return super().has_add_permission(request)
        except:
            return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        if request.user.is_superuser:
            return qs

        try:
            company = request.user.company
            return qs.filter(company=company)
        except:
            messages.error(request, _("Вы не можете добавлять отзыв о компании, пока у вас нет компании"))
            return qs.none()


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    inlines = [ServicePhotoInline]
    prepopulated_fields = {
        'slug_en': ('name_ru',),
        'slug_ru': ('name_ru',),
        'slug_uz': ('name_ru',),
    }
    autocomplete_fields = ('company',)
    list_display = ('get_company_name', 'name_en', 'created_at')
    search_fields = ('company__name', 'name_en', 'name_ru', 'description_en', 'description_ru')
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    def get_company_name(self, obj):
        return obj.company.name

    get_company_name.short_description = _('Компания')
    get_company_name.admin_order_field = 'company__name'

    def has_add_permission(self, request):
        try:
            return bool(request.user.company) and super().has_add_permission(request)
        except AttributeError:
            return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        try:
            return qs.filter(company=request.user.company)
        except AttributeError:
            messages.error(request, _("Вы не можете просматривать услуги, пока у вас нет компании"))
            return qs.none()

    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser:
            return ('company',)
        return super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not obj.pk:
            obj.company = request.user.company
        super().save_model(request, obj, form, change)

    def get_fieldsets(self, request: HttpRequest, obj=None):
        main_fields = [
            'company', 'price', 'currency', 'name_en', 'name_ru', 'slug_en', 'slug_ru', 'slug_uz',
            'description_en', 'description_ru',
        ]

        if not request.user.is_superuser:
            main_fields.remove('company',)

        return [
            (_('Основная информация'), {
                'fields': main_fields,
            }),
        ]
