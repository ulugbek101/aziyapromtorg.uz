"""Public pages, the reviews form and the contact form."""
import json
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from app_main.models import CompanyFeedback
from .factories import make_company, make_product, make_service, make_user


class PublicPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = make_user('owner', dealer=True, superuser=True)
        cls.company = make_company(cls.owner)
        cls.product = make_product(cls.company)
        cls.service = make_service(cls.company)
        cls.dealer_user = make_user('dealer', dealer=True)
        cls.dealer = make_company(cls.dealer_user, name='ENTER ENERGY', main=False)

    def test_every_public_page_renders(self):
        urls = [
            reverse('index'), reverse('requisites'), reverse('reviews'), reverse('services'),
            reverse('service_detail', args=[self.service.slug]), reverse('contacts'), reverse('faq'),
            reverse('gallery'), reverse('categories'), reverse('category_products', args=['kanaty']),
            reverse('dealers'), reverse('dealer_detail', args=[self.dealer.id]), reverse('login'),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_pages_have_viewport_and_no_icon_fonts(self):
        html = self.client.get(reverse('index')).content.decode()
        self.assertIn('name="viewport"', html)
        self.assertNotIn('material-icons', html)
        self.assertNotIn('fontawesome', html)
        self.assertNotIn('cdn.tailwindcss.com', html)
        self.assertIn('css/tailwind', html)
        login_html = self.client.get(reverse('login')).content.decode()
        self.assertNotIn('@tailwindcss/browser', login_html)
        self.assertIn('css/tailwind', login_html)

    @mock.patch('app_main.views.get_usd_to_uzs_rate', return_value='12800')
    def test_product_page_converts_price(self, _rate):
        response = self.client.get(reverse('product', args=[self.product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['value_uzs'], 1280000)

    @mock.patch('app_main.views.get_usd_to_uzs_rate', side_effect=RuntimeError('offline'))
    def test_product_page_survives_rate_failure(self, _rate):
        response = self.client.get(reverse('product', args=[self.product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['value_uzs'])

    def test_unknown_product_is_404(self):
        self.assertEqual(self.client.get(reverse('product', args=['nope'])).status_code, 404)

    def test_review_post_creates_feedback(self):
        response = self.client.post(reverse('reviews'), {
            'company': self.company.id, 'fullname': 'Иван', 'text': 'Отличная компания',
        })
        self.assertRedirects(response, reverse('reviews'))
        self.assertEqual(CompanyFeedback.objects.filter(fullname='Иван', is_checked=False).count(), 1)

    def test_dealer_cabinet_requires_dealer(self):
        self.assertEqual(self.client.get(reverse('dealer_cabinet')).status_code, 302)
        self.client.force_login(make_user('staff'))
        self.assertRedirects(self.client.get(reverse('dealer_cabinet')), reverse('index'))
        self.client.force_login(self.dealer_user)
        self.assertEqual(self.client.get(reverse('dealer_cabinet')).status_code, 200)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', CONTACT_FORM_RATE_LIMIT=2)
class ContactFormTests(TestCase):
    payload = {
        'fullName': 'Иван Петров', 'phoneNumber': '+998901234567', 'email': 'ivan@example.com',
        'message': 'Нужен канат ГОСТ 3064-80',
    }

    @classmethod
    def setUpTestData(cls):
        cls.company = make_company(make_user('owner', dealer=True, superuser=True))

    def setUp(self):
        cache.clear()

    def post(self, payload, ip='203.0.113.5'):
        return self.client.post(
            reverse('contact_request'), json.dumps(payload), content_type='application/json', REMOTE_ADDR=ip,
        )

    def test_valid_request_is_mailed_to_company(self):
        response = self.post(self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        letter = mail.outbox[0]
        self.assertEqual(letter.to, [self.company.email])
        self.assertEqual(letter.reply_to, ['ivan@example.com'])
        self.assertIn('aziyapromtorg.uz', letter.subject)
        self.assertIn('+998901234567', letter.body)

    def test_invalid_request_returns_field_errors(self):
        response = self.post({'fullName': 'A', 'phoneNumber': 'abc', 'email': 'nope', 'message': ''})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.json()['errors']), {'fullName', 'phoneNumber', 'email', 'message'})
        self.assertEqual(len(mail.outbox), 0)

    def test_rate_limit_per_ip(self):
        self.assertEqual(self.post(self.payload).status_code, 200)
        self.assertEqual(self.post(self.payload).status_code, 200)
        self.assertEqual(self.post(self.payload).status_code, 429)
        self.assertEqual(self.post(self.payload, ip='198.51.100.9').status_code, 200)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(reverse('contact_request')).status_code, 405)
