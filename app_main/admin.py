from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin

from .forms import CustomCompanyCreateForm
from .models import Company, Certificate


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
            'fields': ('owner', 'name', 'email', 'is_main_company', 'address', 'short_description', 'logo', 'established_date',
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
