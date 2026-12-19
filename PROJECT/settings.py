from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

from environs import Env

env = Env()
env.read_env()

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = env.str('DJANGO_SECRET_KEY')
DEBUG = env.bool('DEBUG')

if DEBUG:
    ALLOWED_HOSTS = ['*']
else:
    ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')
CSRF_TRUSTED_ORIGINS = env.list('CSRF_TRUSTED_ORIGINS', default=['https://aziyapromtorg.uz'])

DATA_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50 MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50 MB

AUTH_USER_MODEL = 'app_users.CustomUserModel'

INSTALLED_APPS = [
    'daphne',
    'channels',
    'django.contrib.humanize',

    'app_chat',
    'app_users',
    'app_main',

    'modeltranslation',

    "unfold",  # before django.contrib.admin
    "unfold.contrib.filters",  # optional, if special filters are needed
    "unfold.contrib.forms",  # optional, if special form elements are needed
    "unfold.contrib.inlines",  # optional, if special inlines are needed
    "unfold.contrib.import_export",  # optional, if django-import-export package is used
    "unfold.contrib.guardian",  # optional, if django-guardian package is used
    "unfold.contrib.simple_history",  # optional, if django-simple-history package is used

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.sitemaps',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',

    # For translation
    'django.middleware.locale.LocaleMiddleware',

    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'PROJECT.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.i18n',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',

                'app_main.context_processors.site_context',
            ],
        },
    },
]

ASGI_APPLICATION = "PROJECT.asgi.application"
WSGI_APPLICATION = 'PROJECT.wsgi.application'

REDIS_URL = env.str('REDIS_URL', default='redis://127.0.0.1:6379/3')
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {'hosts': [REDIS_URL]},
    }
}

CHAT_ADMIN_MAX_ACTIVE = env.int('CHAT_ADMIN_MAX_ACTIVE', default=1)
CHAT_PRESENCE_TTL = 60
CHAT_RELEASE_GRACE = 15

if DEBUG:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': env.str('DB_NAME'),
            'USER': env.str('DB_USER'),
            'PASSWORD': env.str('DB_PASSWORD'),
            'HOST': env.str('DB_HOST'),
            'PORT': env.str('DB_PORT'),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'ru'
LOCALE_PATHS = [
    BASE_DIR / 'locale',
]
LANGUAGES = [
    ['ru', 'Russian'],
    ['en', 'English'],
    ['uz', 'Uzbek'],
]

TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static-dev',
]
STATIC_ROOT = BASE_DIR / 'static'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'},
}

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_REDIRECT_URL = reverse_lazy('chat_list')
LOGOUT_REDIRECT_URL = reverse_lazy('index')


def is_superuser(request):
    """Sidebar permission: only superusers."""
    return request.user.is_superuser


def is_chat_admin(request):
    """Sidebar permission: staff who are not dealers."""
    return request.user.is_staff and not getattr(request.user, 'is_dealer', False)


def nav_item(title, icon, url_name, permission=None):
    """
    Builds one Unfold sidebar entry.

    Example:
        >>> nav_item('Товары', 'inventory_2', 'admin:app_main_product_changelist')['icon']
        'inventory_2'
    """
    item = {'title': title, 'icon': icon, 'link': reverse_lazy(url_name)}
    if permission is not None:
        item['permission'] = permission
    return item


UNFOLD = {
    'SITE_TITLE': _('Админ панель AZIYA PROM TORG'),
    'SITE_HEADER': 'AZIYA PROM TORG',
    'SITE_SUBHEADER': _('Панель управления'),
    'SITE_URL': '/',
    'SITE_ICON': lambda request: static('images/logo.png'),
    'SITE_SYMBOL': 'factory',
    'SHOW_HISTORY': True,
    'SHOW_VIEW_ON_SITE': True,
    'SHOW_BACK_BUTTON': True,
    'THEME': 'light',
    'BORDER_RADIUS': '10px',
    'COLORS': {
        'base': {
            '50': '249 250 251', '100': '243 244 246', '200': '229 231 235', '300': '209 213 219',
            '400': '156 163 175', '500': '107 114 128', '600': '75 85 99', '700': '55 65 81',
            '800': '31 41 55', '900': '17 24 39', '950': '3 7 18',
        },
        'primary': {
            '50': '254 242 242', '100': '254 226 226', '200': '254 202 202', '300': '252 165 165',
            '400': '248 113 113', '500': '239 68 68', '600': '220 38 38', '700': '185 28 28',
            '800': '153 27 27', '900': '127 29 29', '950': '69 10 10',
        },
        'font': {
            'subtle-light': 'var(--color-base-500)', 'subtle-dark': 'var(--color-base-400)',
            'default-light': 'var(--color-base-700)', 'default-dark': 'var(--color-base-200)',
            'important-light': 'var(--color-base-900)', 'important-dark': 'var(--color-base-100)',
        },
    },
    'STYLES': [lambda request: static('css/admin.css')],
    'SIDEBAR': {
        'show_search': True,
        'show_all_applications': False,
        'navigation': [
            {'title': _('Обзор'), 'separator': False, 'items': [
                nav_item(_('Главная'), 'dashboard', 'admin:index'),
                nav_item(_('Чат с клиентами'), 'forum', 'chat_list', permission=is_chat_admin),
                {'title': _('Открыть сайт'), 'icon': 'public', 'link': '/'},
            ]},
            {'title': _('Каталог'), 'separator': True, 'collapsible': False, 'items': [
                nav_item(_('Категории'), 'category', 'admin:app_main_category_changelist'),
                nav_item(_('Товары'), 'inventory_2', 'admin:app_main_product_changelist'),
                nav_item(_('Услуги'), 'handyman', 'admin:app_main_service_changelist'),
                nav_item(_('Типы доставок'), 'local_shipping', 'admin:app_main_deliverytype_changelist'),
            ]},
            {'title': _('Компания'), 'separator': True, 'collapsible': False, 'items': [
                nav_item(_('Компании'), 'apartment', 'admin:app_main_company_changelist'),
                nav_item(_('Вопросы и ответы'), 'quiz', 'admin:app_main_faq_changelist'),
                nav_item(_('Отзывы о компании'), 'reviews', 'admin:app_main_companyfeedback_changelist'),
                nav_item(_('Отзывы о товарах'), 'rate_review', 'admin:app_main_productfeedback_changelist'),
            ]},
            {'title': _('Чат'), 'separator': True, 'collapsible': False, 'items': [
                nav_item(_('Сессии чата'), 'chat', 'admin:app_chat_chatsession_changelist', permission=is_superuser),
                nav_item(_('Сообщения'), 'mail', 'admin:app_chat_chatmessage_changelist', permission=is_superuser),
            ]},
            {'title': _('Доступ'), 'separator': True, 'collapsible': False, 'items': [
                nav_item(_('Пользователи'), 'group', 'admin:app_users_customusermodel_changelist',
                         permission=is_superuser),
            ]},
        ],
    },
}

EMAIL_BACKEND = env.str('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = env.str('EMAIL_HOST', default='smtp-relay.brevo.com')
EMAIL_PORT = env.int('EMAIL_PORT', default=2525)
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=True)
EMAIL_HOST_USER = env.str('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env.str('EMAIL_HOST_PASSWORD', default='')
EMAIL_TIMEOUT = 10
DEFAULT_FROM_EMAIL = env.str('DEFAULT_FROM_EMAIL', default='Сайт aziyapromtorg.uz <noreply@aziyapromtorg.uz>')
CONTACT_FORM_RATE_LIMIT = env.int('CONTACT_FORM_RATE_LIMIT', default=5)
