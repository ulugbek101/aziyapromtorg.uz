"""Admin forms for users; the permission picker only offers dealer-relevant rights."""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from unfold.forms import UserChangeForm, UserCreationForm

User = get_user_model()

DEALER_MODELS = ('companyfeedback', 'productfeedback', 'faq', 'service', 'category', 'product', 'certificate',
                 'productproperty', 'productphoto', 'servicephoto')
DEALER_PERMISSIONS = [f'{action}_{model}' for model in DEALER_MODELS for action in ('add', 'view', 'change', 'delete')]
DEALER_PERMISSIONS += ['add_company', 'view_company', 'change_company']

ACTION_LABELS = {'add': 'Добавлять', 'view': 'Смотреть', 'change': 'Обновлять', 'delete': 'Удалять'}
MODEL_LABELS = {
    'companyfeedback': 'отзыв о компании', 'productfeedback': 'отзыв о продукте', 'faq': 'вопрос и ответ',
    'service': 'услугу', 'company': 'компанию', 'category': 'категорию', 'product': 'продукт',
    'certificate': 'сертификат', 'productproperty': 'свойство продукта', 'productphoto': 'фото продукта',
    'servicephoto': 'фото услуги',
}


def permission_label(permission):
    """
    Returns a Russian label like "Добавлять продукт" for a dealer permission.

    Example:
        >>> permission_label(Permission.objects.get(codename='add_product'))
        'Добавлять продукт'
    """
    action, _, model = permission.codename.partition('_')
    if action in ACTION_LABELS and model in MODEL_LABELS:
        return f'{ACTION_LABELS[action]} {MODEL_LABELS[model]}'
    return permission.name


class CustomUserCreationForm(UserCreationForm):
    """Unfold-styled user creation form with name and email fields."""

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')


class CustomUserChangeForm(UserChangeForm):
    """Unfold-styled user change form; `user_permissions` lists only dealer rights."""

    class Meta:
        model = User
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field = self.fields.get('user_permissions')
        if field is not None:
            field.queryset = Permission.objects.filter(codename__in=DEALER_PERMISSIONS).select_related('content_type')
            field.label_from_instance = permission_label
