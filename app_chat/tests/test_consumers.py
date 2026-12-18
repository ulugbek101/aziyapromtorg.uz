"""WebSocket flows: visitor writes, admin receives, replies and closes."""
import uuid

from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase, override_settings

from app_chat import services
from app_chat.consumers import AdminConsumer, VisitorConsumer
from app_chat.models import ChatSession
from app_main.tests.factories import make_user

IN_MEMORY = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}


def visitor_communicator(token):
    """Visitor socket for a session token, as the URL router would build it."""
    communicator = WebsocketCommunicator(VisitorConsumer.as_asgi(), f'/ws/chat/visitor/{token}/')
    communicator.scope['url_route'] = {'kwargs': {'token': str(token)}}
    return communicator


def admin_communicator(user):
    """Admin socket authenticated as `user`."""
    communicator = WebsocketCommunicator(AdminConsumer.as_asgi(), '/ws/chat/admin/')
    communicator.scope['user'] = user
    return communicator


async def receive_until(communicator, kind, limit=10, **match):
    """Reads events until one of the given type (and matching session fields) arrives."""
    for _ in range(limit):
        event = await communicator.receive_json_from(timeout=5)
        if event['type'] != kind:
            continue
        session = event.get('session') or {}
        if all(session.get(key) == value for key, value in match.items()):
            return event
    raise AssertionError(f'no {kind} event matching {match}')


make_user_async = database_sync_to_async(make_user)


@override_settings(CHANNEL_LAYERS=IN_MEMORY, CHAT_ADMIN_MAX_ACTIVE=1)
class ChatConsumerTests(TransactionTestCase):
    def setUp(self):
        services.get_redis().flushdb()
        self.admin = make_user('operator1')
        self.dealer = make_user('dealer', dealer=True)
        self.session = ChatSession.objects.create(fullname='Иван Петров')

    async def test_unknown_token_is_rejected(self):
        communicator = visitor_communicator(uuid.uuid4())
        connected, code = await communicator.connect()
        self.assertFalse(connected)
        self.assertEqual(code, 4404)

    async def test_dealer_cannot_open_admin_socket(self):
        communicator = admin_communicator(self.dealer)
        connected, code = await communicator.connect()
        self.assertFalse(connected)
        self.assertEqual(code, 4403)

    async def test_full_conversation(self):
        admin = admin_communicator(self.admin)
        connected, _ = await admin.connect()
        self.assertTrue(connected)
        init = await admin.receive_json_from(timeout=5)
        self.assertEqual(init['type'], 'init')
        self.assertEqual(init['me']['id'], self.admin.id)
        self.assertEqual(init['queue'], [])

        visitor = visitor_communicator(self.session.token)
        connected, _ = await visitor.connect()
        self.assertTrue(connected)
        init = await visitor.receive_json_from(timeout=5)
        self.assertEqual(init['type'], 'init')
        self.assertTrue(init['admins_online'])

        await visitor.send_json_to({'type': 'message', 'text': 'Здравствуйте'})
        own = await receive_until(visitor, 'message')
        self.assertEqual(own['message']['text'], 'Здравствуйте')
        assigned = await receive_until(admin, 'session', status='active')
        self.assertEqual(assigned['session']['admin']['id'], self.admin.id)
        self.assertEqual([m['text'] for m in assigned['messages']], ['Здравствуйте'])

        await visitor.send_json_to({'type': 'message', 'text': 'Есть канат?'})
        await receive_until(visitor, 'message')
        delivered = await receive_until(admin, 'message')
        self.assertEqual(delivered['message']['sender'], 'visitor')
        self.assertEqual(delivered['message']['text'], 'Есть канат?')

        token = str(self.session.token)
        await admin.send_json_to({'type': 'typing', 'token': token, 'is_typing': True})
        typing = await receive_until(visitor, 'typing')
        self.assertTrue(typing['is_typing'])

        await admin.send_json_to({'type': 'message', 'token': token, 'text': 'Добрый день'})
        reply = await receive_until(visitor, 'message')
        self.assertEqual(reply['message']['sender'], 'admin')
        self.assertEqual(reply['message']['text'], 'Добрый день')

        await admin.send_json_to({'type': 'close', 'token': token})
        note = await receive_until(visitor, 'message')
        self.assertEqual(note['message']['sender'], 'system')
        await receive_until(visitor, 'session', status='closed')

        await visitor.disconnect()
        await admin.disconnect()

    async def test_second_admin_gets_queued_visitor(self):
        first = admin_communicator(self.admin)
        await first.connect()
        await first.receive_json_from(timeout=5)
        visitor = visitor_communicator(self.session.token)
        await visitor.connect()
        await visitor.receive_json_from(timeout=5)
        await visitor.send_json_to({'type': 'message', 'text': 'Первый'})
        await receive_until(first, 'session', status='active')

        other = await ChatSession.objects.acreate(fullname='Анна')
        second_visitor = visitor_communicator(other.token)
        await second_visitor.connect()
        await second_visitor.receive_json_from(timeout=5)
        await second_visitor.send_json_to({'type': 'message', 'text': 'Второй'})
        queued = await receive_until(second_visitor, 'session', status='waiting')
        self.assertEqual(queued['session']['queue_position'], 1)

        admin2 = await make_user_async('operator2')
        second_admin = admin_communicator(admin2)
        await second_admin.connect()
        init = await second_admin.receive_json_from(timeout=5)
        self.assertEqual([s['fullname'] for s in init['queue']], ['Анна'])
        assigned = await receive_until(second_admin, 'session', status='active', fullname='Анна')
        self.assertEqual(assigned['session']['admin']['id'], admin2.id)

        for communicator in (first, second_admin, visitor, second_visitor):
            await communicator.disconnect()
