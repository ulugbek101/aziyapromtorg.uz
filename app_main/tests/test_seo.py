"""Sitemap, robots.txt, hreflang, Open Graph, structured data and multilingual slugs."""
import json
import re

from django.test import TestCase, override_settings
from django.utils import translation
from django.urls import reverse

from .factories import make_company, make_product, make_service, make_user


@override_settings(ALLOWED_HOSTS=['testserver', 'aziyapromtorg.uz'])
class SeoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = make_user('owner', dealer=True, superuser=True)
        cls.company = make_company(cls.owner)
        cls.product = make_product(cls.company)
        cls.service = make_service(cls.company)
        cls.dealer = make_company(make_user('dealer', dealer=True), name='ENTER ENERGY', main=False)

    def tearDown(self):
        translation.activate('ru')

    def test_sitemap_lists_every_language_with_alternates(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        xml = response.content.decode()
        for path in ('/ru/', '/uz/', '/en/product/kanat-talevyj/', '/ru/service-detail/logistika/',
                     f'/uz/dealer-detail/{self.dealer.id}/'):
            self.assertIn(f'<loc>https://testserver{path}</loc>', xml)
        self.assertIn('hreflang="x-default"', xml)

    def test_robots_points_to_sitemap_and_hides_private_pages(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response['Content-Type'], 'text/plain; charset=utf-8')
        body = response.content.decode()
        self.assertIn('Sitemap: http://testserver/sitemap.xml', body)
        self.assertIn('Disallow: /ru/admin/', body)
        self.assertIn('Disallow: /uz/dealer-cabinet/', body)

    def test_root_favicon_redirects_to_static(self):
        response = self.client.get('/favicon.ico')
        self.assertEqual(response.status_code, 301)
        self.assertIn('favicon', response['Location'])

    def test_head_has_lang_hreflang_and_single_canonical(self):
        html = self.client.get(reverse('product', args=[self.product.slug])).content.decode()
        self.assertIn('<html lang="ru">', html)
        self.assertEqual(html.count('rel="canonical"'), 1)
        self.assertIn('hreflang="uz" href="http://testserver/uz/product/kanat-talevyj/"', html)
        self.assertIn('hreflang="x-default" href="http://testserver/ru/product/kanat-talevyj/"', html)
        self.assertIn('<title>Канат талевый — купить в Ташкенте | AZIYA PROM TORG</title>', html)

    def test_product_open_graph_is_page_specific(self):
        html = self.client.get(reverse('product', args=[self.product.slug])).content.decode()
        self.assertIn('<meta property="og:type" content="product">', html)
        self.assertIn('<meta property="og:url" content="http://testserver/ru/product/kanat-talevyj/">', html)
        self.assertIn('<meta property="og:title" content="Канат талевый — AZIYA PROM TORG">', html)
        self.assertRegex(html, r'og:image" content="http://testserver/static/images/og-default[^"]*\.jpg"')
        self.assertIn('<meta property="og:locale" content="ru_RU">', html)
        self.assertIn('<meta property="og:locale:alternate" content="uz_UZ">', html)

    def test_product_structured_data(self):
        html = self.client.get(reverse('product', args=[self.product.slug])).content.decode()
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)]
        types = {block['@type'] for block in blocks}
        self.assertEqual(types, {'Organization', 'Product', 'BreadcrumbList'})
        product = next(block for block in blocks if block['@type'] == 'Product')
        self.assertEqual(product['offers']['priceCurrency'], 'USD')
        self.assertEqual(product['offers']['url'], 'http://testserver/ru/product/kanat-talevyj/')

    def test_every_page_has_exactly_one_h1(self):
        for name in ('index', 'categories', 'services', 'dealers', 'contacts', 'faq'):
            with self.subTest(page=name):
                html = self.client.get(reverse(name)).content.decode()
                self.assertEqual(html.count('<h1'), 1)

    def test_slug_from_another_language_opens_the_page(self):
        self.assertEqual(self.client.get('/uz/product/kanat-talevyj/').status_code, 200)
        self.product.slug_uz = 'tal-arqoni'
        self.product.save()
        response = self.client.get('/uz/product/kanat-talevyj/')
        self.assertRedirects(response, '/uz/product/tal-arqoni/', status_code=301, fetch_redirect_response=False)
        self.assertEqual(self.client.get('/uz/product/tal-arqoni/').status_code, 200)

    def test_private_pages_are_noindex(self):
        html = self.client.get(reverse('login')).content.decode()
        self.assertIn('name="robots" content="noindex, nofollow"', html)
