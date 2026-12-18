"""Login redirects by role and logout."""
from django.test import TestCase
from django.urls import reverse

from app_main.tests.factories import make_user


class LoginTests(TestCase):
    def test_dealer_lands_in_admin(self):
        make_user('dealer', dealer=True)
        response = self.client.post(reverse('login'), {'username': 'dealer', 'password': 'pass12345'})
        self.assertRedirects(response, reverse('admin:index'), fetch_redirect_response=False)

    def test_chat_admin_lands_in_chat(self):
        make_user('operator')
        response = self.client.post(reverse('login'), {'username': 'operator', 'password': 'pass12345'})
        self.assertRedirects(response, reverse('chat_list'), fetch_redirect_response=False)

    def test_wrong_password_shows_error(self):
        make_user('operator')
        response = self.client.post(reverse('login'), {'username': 'operator', 'password': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Неверный email или пароль')

    def test_logout_sends_staff_to_login(self):
        self.client.force_login(make_user('operator'))
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
