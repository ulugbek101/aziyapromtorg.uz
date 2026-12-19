"""Template tags for hreflang links, absolute URLs and JSON-LD structured data."""
import json

from django import template
from django.conf import settings
from django.urls import reverse
from django.utils import translation
from django.utils.safestring import mark_safe

from app_main.seo import localized_slug

register = template.Library()

OG_LOCALES = {'ru': 'ru_RU', 'uz': 'uz_UZ', 'en': 'en_US'}
AVAILABILITY = {True: 'https://schema.org/InStock', False: 'https://schema.org/OutOfStock'}


def _json_ld(data):
    payload = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


def _localized_path(request, obj, code):
    match = request.resolver_match
    kwargs = dict(match.kwargs)
    with translation.override(code):
        if obj is not None and 'slug' in kwargs:
            kwargs['slug'] = localized_slug(obj)
        return reverse(match.view_name, kwargs=kwargs)


@register.simple_tag(takes_context=True)
def abs_url(context, path):
    """
    Absolute URL for a site-relative path, as social networks require for images.

    Example:
        {% abs_url product.productphoto_set.first.image.url %}
    """
    return context['request'].build_absolute_uri(path)


@register.simple_tag(takes_context=True)
def hreflang_links(context):
    """
    <link rel="alternate" hreflang> tags for the current page in every language plus x-default.

    Example:
        {% hreflang_links %}
    """
    request = context.get('request')
    if request is None or request.resolver_match is None:
        return ''
    obj = context.get('product') or context.get('category') or context.get('service')
    links = []
    for code, _name in settings.LANGUAGES:
        url = request.build_absolute_uri(_localized_path(request, obj, code))
        links.append(f'<link rel="alternate" hreflang="{code}" href="{url}">')
        if code == settings.LANGUAGE_CODE:
            links.append(f'<link rel="alternate" hreflang="x-default" href="{url}">')
    return mark_safe('\n'.join(links))


@register.simple_tag
def og_locale(code):
    """
    Open Graph locale for a language code.

    Example:
        >>> og_locale('uz')
        'uz_UZ'
    """
    return OG_LOCALES.get(code, code)


@register.simple_tag(takes_context=True)
def ld_organization(context):
    """
    JSON-LD Organization block for the main company.

    Example:
        {% ld_organization %}
    """
    company = context.get('company')
    request = context['request']
    if company is None:
        return ''
    same_as = [link for link in (company.telegram, company.instagram, company.whatsapp) if link]
    data = {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        'name': company.name,
        'url': request.build_absolute_uri('/'),
        'logo': request.build_absolute_uri(company.logo.url) if company.logo else None,
        'email': company.email,
        'telephone': company.phone_number,
        'address': {'@type': 'PostalAddress', 'streetAddress': company.address, 'addressCountry': 'UZ'},
        'sameAs': same_as,
    }
    return _json_ld({key: value for key, value in data.items() if value})


@register.simple_tag(takes_context=True)
def ld_product(context, product):
    """
    JSON-LD Product block with an Offer built from the product price and stock.

    Example:
        {% ld_product product %}
    """
    request = context['request']
    photos = [request.build_absolute_uri(photo.image.url) for photo in product.productphoto_set.all()]
    price = product.discount_price if product.is_discounted and product.discount_price else product.price
    data = {
        '@context': 'https://schema.org',
        '@type': 'Product',
        'name': product.name,
        'description': product.description,
        'image': photos,
        'category': product.category.name,
        'brand': {'@type': 'Organization', 'name': product.company.name},
        'offers': {
            '@type': 'Offer',
            'url': request.build_absolute_uri(product.get_absolute_url()),
            'priceCurrency': product.currency.upper(),
            'price': str(price),
            'availability': AVAILABILITY[product.in_stock > 0],
        },
    }
    if not price:
        del data['offers']['price']
    return _json_ld(data)


@register.simple_tag(takes_context=True)
def ld_breadcrumbs(context, *items):
    """
    JSON-LD BreadcrumbList from alternating name, url arguments; the last url may be empty.

    Example:
        {% url 'index' as home %}{% ld_breadcrumbs _('Главная') home product.name '' %}
    """
    request = context['request']
    elements = []
    for position, index in enumerate(range(0, len(items), 2), 1):
        element = {'@type': 'ListItem', 'position': position, 'name': str(items[index])}
        if items[index + 1]:
            element['item'] = request.build_absolute_uri(items[index + 1])
        elements.append(element)
    return _json_ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': elements})
