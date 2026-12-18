"""Admin pages for superusers, dealers and chat operators."""
from django.contrib import admin
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from app_main.models import Product
from .factories import make_company, make_product, make_user


def admin_urls(model, obj=None):
    """Changelist, add and (with `obj`) change URLs of a model admin."""
    info = (model._meta.app_label, model._meta.model_name)
    urls = [reverse('admin:%s_%s_changelist' % info), reverse('admin:%s_%s_add' % info)]
    if obj is not None:
        urls.append(reverse('admin:%s_%s_change' % info, args=[obj.pk]))
    return urls


class SuperuserAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.superuser = make_user('root', superuser=True)
        cls.company = make_company(make_user('owner', dealer=True))
        cls.product = make_product(cls.company)

    def test_all_registered_admin_pages_render(self):
        self.client.force_login(self.superuser)
        for model in admin.site._registry:
            for url in admin_urls(model, model.objects.order_by('pk').first()):
                with self.subTest(url=url):
                    self.assertEqual(self.client.get(url).status_code, 200)

    def test_superuser_without_company_can_add(self):
        self.client.force_login(self.superuser)
        self.assertEqual(self.client.get(reverse('admin:app_main_product_add')).status_code, 200)

    def test_product_change_saves(self):
        self.client.force_login(self.superuser)
        url = reverse('admin:app_main_product_change', args=[self.product.pk])
        data = {
            'company': self.company.pk, 'category': self.product.category_id, 'name_ru': 'Канат новый',
            'slug_ru': 'kanat-novyj', 'description_ru': 'Описание', 'price': '150.00', 'currency': 'usd',
            'in_stock': 5, 'delivery_free_range': '',
            'productproperty_set-TOTAL_FORMS': 0, 'productproperty_set-INITIAL_FORMS': 0,
            'productphoto_set-TOTAL_FORMS': 0, 'productphoto_set-INITIAL_FORMS': 0,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302, response.content[:500])
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Канат новый')


class DealerAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dealer = make_user('dealer', dealer=True)
        cls.company = make_company(cls.dealer, name='ENTER ENERGY', main=False)
        cls.own_product = make_product(cls.company, slug='own')
        other = make_company(make_user('other', dealer=True), name='OTHER', main=False)
        cls.foreign_product = make_product(other, name='Чужой', slug='foreign')
        cls.homeless = make_user('homeless', dealer=True)
        perms = Permission.objects.filter(content_type__app_label='app_main')
        cls.dealer.user_permissions.set(perms)
        cls.homeless.user_permissions.set(perms)

    def test_dealer_sees_only_own_products(self):
        self.client.force_login(self.dealer)
        response = self.client.get(reverse('admin:app_main_product_changelist'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['cl'].result_list), [self.own_product])
        self.assertEqual(self.client.get(reverse('admin:app_main_product_add')).status_code, 200)

    def test_dealer_cannot_open_foreign_product(self):
        self.client.force_login(self.dealer)
        url = reverse('admin:app_main_product_change', args=[self.foreign_product.pk])
        self.assertEqual(self.client.get(url).status_code, 302)

    def test_dealer_without_company_cannot_add(self):
        self.client.force_login(self.homeless)
        self.assertEqual(self.client.get(reverse('admin:app_main_product_changelist')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:app_main_product_add')).status_code, 403)
        self.assertEqual(Product.objects.count(), 2)


class OperatorAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.operator = make_user('operator')
        company = make_company(make_user('owner', dealer=True), name='MAIN')
        cls.product = make_product(company, slug='p1')
        codes = ['view_product', 'view_companyfeedback', 'change_companyfeedback']
        cls.operator.user_permissions.set(
            Permission.objects.filter(content_type__app_label='app_main', codename__in=codes))

    def test_operator_sees_all_products_but_cannot_add(self):
        self.client.force_login(self.operator)
        response = self.client.get(reverse('admin:app_main_product_changelist'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['cl'].result_list), [self.product])
        self.assertEqual(self.client.get(reverse('admin:app_main_product_add')).status_code, 403)

    def test_operator_has_no_user_or_chat_admin(self):
        self.client.force_login(self.operator)
        self.assertEqual(self.client.get(reverse('admin:app_users_customusermodel_changelist')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:app_chat_chatsession_changelist')).status_code, 403)
        self.assertEqual(self.client.get(reverse('chat_list')).status_code, 200)
