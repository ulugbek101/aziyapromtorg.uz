from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.conf import settings
from django.utils.translation import gettext_lazy as _

admin.site.site_header = 'Ваша админка'
admin.site.site_title = 'Ваш админ портал'
admin.site.index_title = _('Добро пожаловать на административный сайт компании "Allintorg"')

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
]

urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('app_main.urls')),
    path('users/', include('app_users.urls')),
    path('chat/', include('app_chat.urls')),
)

if settings.DEBUG:
    urlpatterns += static(prefix=settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(prefix=settings.STATIC_URL, document_root=settings.STATIC_ROOT)
