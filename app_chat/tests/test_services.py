"""Queue, dispatch, presence and closing logic of the chat."""
from django.test import TestCase, override_settings

from app_chat import services
from app_chat.models import ChatMessage, ChatSession
from app_main.tests.factories import make_user


@override_settings(CHAT_ADMIN_MAX_ACTIVE=1)
class ChatServicesTests(TestCase):
    def setUp(self):
        services.get_redis().flushdb()
        self.admin = make_user('operator1')
        self.admin2 = make_user('operator2')
        self.visitor = ChatSession.objects.create(fullname='Иван Петров')

    def test_is_chat_admin(self):
        self.assertTrue(services.is_chat_admin(self.admin))
        self.assertFalse(services.is_chat_admin(make_user('dealer', dealer=True)))
        self.assertFalse(services.is_chat_admin(make_user('visitor', staff=False)))

    def test_presence_counts_connections(self):
        self.assertEqual(services.admin_connected(self.admin), 1)
        self.assertEqual(services.admin_connected(self.admin), 2)
        self.assertEqual([a['id'] for a in services.online_admins()], [self.admin.id])
        self.assertEqual(services.admin_disconnected(self.admin), 1)
        self.assertEqual(services.admin_disconnected(self.admin), 0)
        self.assertEqual(services.online_admins(), [])
        self.assertFalse(services.is_admin_online(self.admin.id))

    def test_message_from_visitor_queues_and_dispatches_to_free_admin(self):
        services.admin_connected(self.admin)
        services.add_message(self.visitor, ChatMessage.Sender.VISITOR, 'Здравствуйте')
        self.assertTrue(services.enqueue(self.visitor))
        self.assertFalse(services.enqueue(self.visitor))
        assigned = services.dispatch()
        self.assertEqual([s.pk for s in assigned], [self.visitor.pk])
        self.visitor.refresh_from_db()
        self.assertEqual(self.visitor.status, ChatSession.Status.ACTIVE)
        self.assertEqual(self.visitor.admin, self.admin)

    def test_busy_admin_leaves_second_visitor_in_queue(self):
        services.admin_connected(self.admin)
        services.enqueue(self.visitor)
        services.dispatch()
        second = ChatSession.objects.create(fullname='Анна')
        services.enqueue(second)
        self.assertEqual(services.dispatch(), [])
        second.refresh_from_db()
        self.assertEqual(second.status, ChatSession.Status.WAITING)
        self.assertEqual(services.queue_position(second), 1)
        services.admin_connected(self.admin2)
        assigned = services.dispatch()
        self.assertEqual([(s.pk, s.admin_id) for s in assigned], [(second.pk, self.admin2.id)])

    def test_dispatch_prefers_least_loaded_admin(self):
        with override_settings(CHAT_ADMIN_MAX_ACTIVE=2):
            services.admin_connected(self.admin)
            services.admin_connected(self.admin2)
            services.enqueue(self.visitor)
            services.dispatch()
            second = ChatSession.objects.create(fullname='Анна')
            services.enqueue(second)
            services.dispatch()
            second.refresh_from_db()
            self.visitor.refresh_from_db()
            self.assertNotEqual(second.admin_id, self.visitor.admin_id)

    def test_offline_admin_sessions_return_to_queue_front(self):
        services.admin_connected(self.admin)
        services.enqueue(self.visitor)
        services.dispatch()
        services.admin_disconnected(self.admin)
        released = services.release_sessions()
        self.assertEqual([s.pk for s in released], [self.visitor.pk])
        self.visitor.refresh_from_db()
        self.assertEqual(self.visitor.status, ChatSession.Status.WAITING)
        self.assertIsNone(self.visitor.admin)

    def test_take_respects_capacity(self):
        services.enqueue(self.visitor)
        self.assertTrue(services.take(self.visitor, self.admin))
        second = ChatSession.objects.create(fullname='Анна')
        services.enqueue(second)
        self.assertFalse(services.take(second, self.admin))
        self.assertTrue(services.take(second, self.admin2))

    def test_close_adds_system_note_and_reopen_queues_again(self):
        services.enqueue(self.visitor)
        services.take(self.visitor, self.admin)
        self.visitor.refresh_from_db()
        self.assertIsNone(services.close(self.visitor, self.admin2, 'note'))
        note = services.close(self.visitor, self.admin, 'Чат завершён')
        self.assertEqual(note.sender_type, ChatMessage.Sender.SYSTEM)
        self.visitor.refresh_from_db()
        self.assertEqual(self.visitor.status, ChatSession.Status.CLOSED)
        self.assertTrue(services.enqueue(self.visitor))

    def test_unread_and_mark_read(self):
        services.add_message(self.visitor, ChatMessage.Sender.VISITOR, 'раз')
        services.add_message(self.visitor, ChatMessage.Sender.VISITOR, 'два')
        services.add_message(self.visitor, ChatMessage.Sender.ADMIN, 'ответ', admin=self.admin)
        self.assertEqual(services.unread_count(self.visitor), 2)
        services.mark_read(self.visitor)
        self.assertEqual(services.unread_count(self.visitor), 0)
        data = services.serialize_session(self.visitor, with_unread=True)
        self.assertEqual(data['unread'], 0)
        self.assertEqual(data['last_message']['text'], 'ответ')
