"""robots.txt, the root favicon and slug lookups that work in every language."""
from django.conf import settings
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import redirect
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET

ROBOTS_DISALLOW = ('admin/', 'chat/', 'users/', 'dealer-cabinet/', 'contact/')


@require_GET
@cache_control(max_age=86400, public=True)
def robots_txt(request):
    """
    Plain-text robots.txt pointing crawlers to the sitemap and away from private pages.

    Example:
        GET /robots.txt
    """
    lines = ['User-agent: *', 'Disallow: /i18n/']
    for code, _name in settings.LANGUAGES:
        lines += [f'Disallow: /{code}/{path}' for path in ROBOTS_DISALLOW]
    lines += ['Allow: /', '', f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}", '']
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')


@require_GET
def favicon(request):
    """
    Redirects the conventional /favicon.ico to the hashed static file.

    Example:
        GET /favicon.ico -> 301 /static/favicon.<hash>.ico
    """
    return redirect(static('favicon.ico'), permanent=True)


def localized_slug(obj):
    """
    Slug for the active language, falling back to the default language when the translation is empty.

    Example:
        >>> with translation.override('uz'):
        ...     localized_slug(product)
        'kanat-talevyj'
    """
    return obj.slug or getattr(obj, f'slug_{settings.LANGUAGE_CODE}', '') or ''


def slug_lookup(slug):
    """
    Q object matching a slug in any site language, so a Russian slug still opens the Uzbek page.

    Example:
        >>> Product.objects.get(slug_lookup('kanat-talevyj'))
        <Product: Канат талевый>
    """
    query = Q()
    for code, _name in settings.LANGUAGES:
        query |= Q(**{f'slug_{code}': slug})
    return query
