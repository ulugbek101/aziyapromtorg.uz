from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from app_main.seo import favicon, robots_txt
from app_main.sitemaps import SITEMAPS

admin.site.site_header = 'AZIYA PROM TORG'
admin.site.site_title = _('Админ панель AZIYA PROM TORG')
admin.site.index_title = _('Панель управления AZIYA PROM TORG')

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    path('sitemap.xml', sitemap, {'sitemaps': SITEMAPS}, name='sitemap'),
    path('robots.txt', robots_txt, name='robots'),
    path('favicon.ico', favicon, name='favicon'),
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
