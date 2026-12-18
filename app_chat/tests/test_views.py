"""Visitor session bootstrap and access to the admin chat page."""
import json

from django.test import TestCase
from django.urls import reverse

from app_chat.models import ChatSession
from app_main.tests.factories import make_user


class StartChatTests(TestCase):
    def start(self, payload):
        return self.client.post(reverse('chat_start'), json.dumps(payload), content_type='application/json')

    def test_creates_session_and_returns_token(self):
        response = self.start({'fullname': 'Иван Петров'})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['fullname'], 'Иван Петров')
        self.assertEqual(data['status'], 'new')
        self.assertTrue(ChatSession.objects.filter(token=data['token']).exists())

    def test_short_name_is_rejected(self):
        response = self.start({'fullname': 'Ив'})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ChatSession.objects.count(), 0)

    def test_existing_token_resumes_and_renames(self):
        session = ChatSession.objects.create(fullname='Иван')
        response = self.start({'token': str(session.token), 'fullname': 'Иван Петров'})
        self.assertEqual(response.json()['token'], str(session.token))
        session.refresh_from_db()
        self.assertEqual(session.fullname, 'Иван Петров')
        self.assertEqual(ChatSession.objects.count(), 1)


class ChatPageAccessTests(TestCase):
    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse('chat_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_dealer_is_sent_home(self):
        self.client.force_login(make_user('dealer', dealer=True))
        self.assertRedirects(self.client.get(reverse('chat_list')), reverse('index'))

    def test_staff_opens_chat(self):
        self.client.force_login(make_user('operator'))
        response = self.client.get(reverse('chat_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="adminChat"')
