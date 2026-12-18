"""Forms for the catalog app."""
from django import forms

from .models import Company


class CompanyForm(forms.ModelForm):
    """Company profile form without the owner field, used by the dealer cabinet."""

    class Meta:
        model = Company
        exclude = ['owner']
