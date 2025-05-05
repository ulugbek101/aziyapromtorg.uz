from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from .forms import CustomCompanyCreateForm
from .models import Company, Certificate, Product, ProductFeedback, ProductPhoto, ProductProperty, FAQ, DeliveryType, \
    CompanyFeedback, Category, ServicePhoto, Service


class CertificateInline(admin.TabularInline):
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
    list_display = ('name', 'phone_number', 'work_days')
    inlines = [CertificateInline]
    ordering = ('created_at',)
    list_filter = ('created_at', 'updated_at')
    list_per_page = 50
    search_fields = ('name', 'phone_number', 'email', 'short_description')

    # Customize the fields in the admin form
    fieldsets = (
        (None, {
            'fields': (
                'owner', 'name', 'email', 'is_main_company', 'address', 'short_description', 'logo', 'established_date',
                'inn', 'phone_number', 'work_days')
        }),
        (_('Время'), {
            'fields': ('work_start_time', 'work_end_time'),
        }),
        (_('Соц. сети'), {
            'fields': ('telegram', 'instagram', 'whatsapp'),
        }),
        (_('Доп. информация'), {
            'fields': ('description_1', 'description_2', 'description_3')
        }),
        (_('Обучение персонала'), {
            'fields': ('is_employee_study', 'employee_study_description')
        }),
    )


class ProductPropertyInline(admin.TabularInline):
    model = ProductProperty
    extra = 1
    fields = ('key', 'value')
    verbose_name = _('Свойство продукта')
    verbose_name_plural = _('Свойства продукта')
    classes = ['collapse']


class ProductPhotoInline(admin.TabularInline):
    model = ProductPhoto
    extra = 1
    fields = ('image',)
    verbose_name = _('Фото продукта')
    verbose_name_plural = _('Фото продукта')
    classes = ['collapse']


class ServicePhotoInline(admin.TabularInline):
    model = ServicePhoto
    extra = 1
    fields = ('image',)
    verbose_name = _('Фото услуги')
    verbose_name_plural = _('Фото услуг')
    classes = ['collapse']


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ('name', 'created_at')  # simplified
    prepopulated_fields = {
        'slug': ('name',)
    }
    search_fields = ('name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    inlines = [ProductPropertyInline, ProductPhotoInline]
    autocomplete_fields = ('company', 'category')
    prepopulated_fields = {
        'slug': ('name',)
    }
    list_display = ('name', 'get_image', 'created_at')  # simplified
    search_fields = ('name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    def get_image(self, obj):
        image_obj = obj.productphoto_set.first()
        if image_obj and image_obj.image:
            return format_html(f'<img src="{image_obj.image.url}" style="height: 40px;"/>', )
        else:
            return "-"

    get_image.short_description = _('Изображение')


@admin.register(ProductFeedback)
class ProductFeedbackAdmin(ModelAdmin):
    autocomplete_fields = ('product',)
    list_display = ('product', 'created_at')
    search_fields = ('product__name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')


@admin.register(ProductPhoto)
class ProductPhotoAdmin(ModelAdmin):
    list_display = ('product', 'created_at')
    search_fields = ('product__name',)
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')


@admin.register(ProductProperty)
class ProductPropertyAdmin(ModelAdmin):
    list_display = ('product', 'key', 'value')
    search_fields = ('product__name', 'key', 'value')
    ordering = ('product',)
    list_filter = ('created_at', 'updated_at')


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    autocomplete_fields = ('company',)
    list_display = ('question',)
    search_fields = ('question', 'answer')
    list_filter = ('created_at', 'updated_at')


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


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    inlines = [ServicePhotoInline]
    prepopulated_fields = {
        'slug': ('name',)
    }
    autocomplete_fields = ('company',)
    list_display = ('get_company_name', 'name', 'created_at')
    search_fields = ('company__name', 'name', 'description')
    ordering = ('-created_at',)
    list_filter = ('created_at', 'updated_at')

    def get_company_name(self, obj):
        return obj.company.name

    get_company_name.short_description = 'Company'
    get_company_name.admin_order_field = 'company__name'
