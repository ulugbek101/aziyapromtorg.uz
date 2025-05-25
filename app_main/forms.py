from django import forms
from .models import Company


class CustomCompanyCreateForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        default_input_class = (
            'border border-base-200 bg-white font-medium min-w-20 placeholder-base-400 rounded shadow-sm '
            'text-font-default-light text-sm focus:ring focus:ring-primary-300 focus:border-primary-600 '
            'focus:outline-none group-[.errors]:border-red-600 group-[.errors]:focus:ring-red-200 '
            'dark:bg-base-900 dark:border-base-700 dark:text-font-default-dark '
            'dark:focus:border-primary-600 dark:focus:ring-primary-700 dark:focus:ring-opacity-50 '
            'dark:group-[.errors]:border-red-500 dark:group-[.errors]:focus:ring-red-600/40 px-3 py-2 w-full max-w-2xl'
        )

        default_select_class = (
            'border border-base-200 bg-white font-medium min-w-20 placeholder-base-400 rounded shadow-sm '
            'text-font-default-light text-sm focus:ring focus:ring-primary-300 focus:border-primary-600 '
            'focus:outline-none group-[.errors]:border-red-600 group-[.errors]:focus:ring-red-200 '
            'dark:bg-base-900 dark:border-base-700 dark:text-font-default-dark '
            'dark:focus:border-primary-600 dark:focus:ring-primary-700 dark:focus:ring-opacity-50 '
            'dark:group-[.errors]:border-red-500 dark:group-[.errors]:focus:ring-red-600/40 px-3 py-2 w-full max-w-2xl appearance-none'
        )

        default_checkbox_class = (
            'rounded border-base-300 text-primary-600 shadow-sm focus:ring-primary-500 '
            'dark:border-base-600 dark:focus:ring-primary-500 dark:ring-offset-base-800 '
            'h-5 w-5'
        )

        for field_name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.Select):
                field.widget.attrs.update({'class': default_select_class})
            elif isinstance(widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': default_checkbox_class})
            else:
                field.widget.attrs.update({'class': default_input_class})


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        exclude = ['owner']
