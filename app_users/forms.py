from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import Permission

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Manually add 'form-control' (or Unfold compatible classes) to password fields
        self.fields['password1'].widget.attrs.update({
                                                         'class': 'border border-base-200 bg-white font-medium min-w-20 placeholder-base-400 rounded shadow-sm text-font-default-light text-sm focus:ring focus:ring-primary-300 focus:border-primary-600 focus:outline-none group-[.errors]:border-red-600 group-[.errors]:focus:ring-red-200 dark:bg-base-900 dark:border-base-700 dark:text-font-default-dark dark:focus:border-primary-600 dark:focus:ring-primary-700 dark:focus:ring-opacity-50 dark:group-[.errors]:border-red-500 dark:group-[.errors]:focus:ring-red-600/40 px-3 py-2 w-full max-w-2xl '})
        self.fields['password2'].widget.attrs.update({
                                                         'class': 'border border-base-200 bg-white font-medium min-w-20 placeholder-base-400 rounded shadow-sm text-font-default-light text-sm focus:ring focus:ring-primary-300 focus:border-primary-600 focus:outline-none group-[.errors]:border-red-600 group-[.errors]:focus:ring-red-200 dark:bg-base-900 dark:border-base-700 dark:text-font-default-dark dark:focus:border-primary-600 dark:focus:ring-primary-700 dark:focus:ring-opacity-50 dark:group-[.errors]:border-red-500 dark:group-[.errors]:focus:ring-red-600/40 px-3 py-2 w-full max-w-2xl '})


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        allowed_codenames = [
            'add_company'
            'view_company',
            'change_company',
            'delete_company',

            'add_category',
            'view_category',
            'change_category',
            'delete_category',

            'add_product',
            'view_product',
            'change_product',
            'delete_product',

            'add_certificate',
            'view_certificate',
            'change_certificate',
            'delete_certificate',
        ]

        self.fields['user_permissions'].queryset = Permission.objects.filter(codename__in=allowed_codenames)
        print(self.fields['user_permissions'].queryset.count())
        self.fields['user_permissions'].label_from_instance = lambda obj: {
            'add_company': 'Добавлять категорию',
            'view_company': 'Смотреть компанию',
            'change_company': 'Обновлять компанию',
            'delete_company': 'Удалять компанию',

            'add_category': 'Добавлять категорию',
            'view_category': 'Смотреть категорию',
            'change_category': 'Обновлять категорию',
            'delete_category': 'Удалять категорию',

            'add_product': 'Добавлять продукт',
            'view_product': 'Смотреть продукт',
            'change_product': 'Обновлять продукт',
            'delete_product': 'Удалять продукт',

            'add_certificate': 'Добавлять сертификат',
            'view_certificate': 'Смотреть сертификат',
            'change_certificate': 'Обновлять сертификат',
            'delete_certificate': 'Удалять сертификат',
        }.get(obj.codename, obj.name)
