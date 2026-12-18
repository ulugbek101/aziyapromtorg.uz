"""Permission choices offered to dealers in the user admin form."""
from django.test import TestCase

from app_users.forms import DEALER_PERMISSIONS, permission_label
from django.contrib.auth.models import Permission


class DealerPermissionsTests(TestCase):
    def test_inline_models_are_included(self):
        for codename in ('add_productphoto', 'change_productproperty', 'add_servicephoto', 'add_certificate'):
            self.assertIn(codename, DEALER_PERMISSIONS)

    def test_labels_are_russian(self):
        perm = Permission.objects.get(content_type__app_label='app_main', codename='add_productphoto')
        self.assertEqual(permission_label(perm), 'Добавлять фото продукта')
