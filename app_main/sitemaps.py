"""Sitemaps for the public pages, with alternate links for every site language."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from app_main.models import Category, Company, Product, Service


class LocalizedSitemap(Sitemap):
    """Base class: every URL is listed once per language with hreflang alternates."""

    i18n = True
    alternates = True
    x_default = True
    protocol = 'https'


class StaticSitemap(LocalizedSitemap):
    """
    Pages without a database object behind them.

    Example:
        >>> StaticSitemap().location('contacts')
        '/ru/contacts/'
    """

    changefreq = 'weekly'

    def items(self):
        return ['index', 'categories', 'services', 'dealers', 'reviews', 'faq', 'contacts', 'requisites', 'gallery']

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return 1.0 if item == 'index' else 0.7


class CategorySitemap(LocalizedSitemap):
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Category.objects.order_by('pk')

    def lastmod(self, obj):
        return obj.updated_at


class ProductSitemap(LocalizedSitemap):
    changefreq = 'weekly'
    priority = 0.9

    def items(self):
        return Product.objects.order_by('pk')

    def lastmod(self, obj):
        return obj.updated_at


class ServiceSitemap(LocalizedSitemap):
    changefreq = 'monthly'
    priority = 0.6

    def items(self):
        return Service.objects.order_by('pk')

    def lastmod(self, obj):
        return obj.updated_at


class DealerSitemap(LocalizedSitemap):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        return Company.objects.filter(is_main_company=False).order_by('pk')

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    'static': StaticSitemap,
    'categories': CategorySitemap,
    'products': ProductSitemap,
    'services': ServiceSitemap,
    'dealers': DealerSitemap,
}
