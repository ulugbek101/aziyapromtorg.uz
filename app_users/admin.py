"""User admin, visible to superusers only."""
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin

from .forms import CustomUserCreationForm, CustomUserChangeForm

User = get_user_model()

admin.site.unregister(Group)


@admin.register(User)
class MyUserAdmin(BaseUserAdmin, ModelAdmin):
    """User admin with the dealer flag and a dealer-only permission picker."""

    add_form = CustomUserCreationForm
    form = CustomUserChangeForm

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('username', 'first_name', 'last_name')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('Permissions'), {'fields': ('is_active', 'is_dealer', 'is_staff', 'is_superuser', 'user_permissions')}),
    )

    list_display = ('username', 'first_name', 'last_name', 'is_staff', 'is_active', 'is_superuser')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)
    list_filter = ['created', 'updated']
    list_per_page = 50

    def has_module_permission(self, request) -> bool:
        return request.user.is_superuser
