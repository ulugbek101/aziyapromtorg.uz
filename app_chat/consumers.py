"""WebSocket consumers of the live chat: one for visitors, one for admins."""
import asyncio

from channels.db import database_sync_to_async as db
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.conf import settings
from django.utils.translation import gettext as _

from . import services
from .models import ChatMessage, ChatSession

ADMINS_GROUP = 'chat_admins'
VISITORS_GROUP = 'chat_visitors'


def admin_group(admin_id):
    """Channel group that reaches every open tab of one admin."""
    return f'chat_admin_{admin_id}'


def visitor_group(token):
    """Channel group that reaches every open tab of one visitor session."""
    return f'chat_visitor_{token}'


class ChatConsumerBase(AsyncJsonWebsocketConsumer):
    """
    Shared broadcast helpers; the channel-layer event type `relay` forwards a payload as is.

    Example:
        >>> await self.relay_to(ADMINS_GROUP, {'type': 'presence', 'admins': []})
    """

    async def relay(self, event):
        """Forwards a channel-layer `relay` event payload to this socket."""
        await self.send_json(event['payload'])

    async def relay_to(self, group, payload):
        """Sends a payload to every socket in a group."""
        await self.channel_layer.group_send(group, {'type': 'relay', 'payload': payload})

    async def broadcast_presence(self):
        """Tells admins who is online and lets visitors refresh their status line."""
        admins = await db(services.online_admins)()
        await self.relay_to(ADMINS_GROUP, {'type': 'presence', 'admins': admins})
        await self.channel_layer.group_send(VISITORS_GROUP, {'type': 'visitor_presence'})

    async def broadcast_session(self, session, messages=None):
        """Pushes a session snapshot (optionally with its history) to admins and to the visitor."""
        payload = {'type': 'session', 'session': await db(services.serialize_session)(session, True)}
        if messages is not None:
            payload['messages'] = messages
        await self.relay_to(ADMINS_GROUP, payload)
        await self.channel_layer.group_send(visitor_group(session.token), {'type': 'visitor_session'})

    async def run_dispatch(self):
        """Releases sessions of offline admins, assigns queued ones to free admins and announces changes."""
        released = await db(services.release_sessions)()
        assigned = await db(services.dispatch)()
        for session in released:
            await self.broadcast_session(session)
        for session in assigned:
            messages = await db(services.session_messages)(session)
            await self.broadcast_session(session, messages)
        if released or assigned:
            await self.channel_layer.group_send(VISITORS_GROUP, {'type': 'visitor_queue'})


class VisitorConsumer(ChatConsumerBase):
    """
    Socket of a site visitor at /ws/chat/visitor/<token>/.

    Incoming: message, typing, heartbeat. Outgoing: init, session, presence, message, typing.
    """

    async def connect(self):
        """Accepts a known session token, marks the visitor online and sends the initial state."""
        token = self.scope['url_route']['kwargs']['token']
        self.session = await db(lambda: ChatSession.objects.select_related('admin').filter(token=token).first())()
        if self.session is None:
            await self.close(code=4404)
            return
        self.group = visitor_group(self.session.token)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.channel_layer.group_add(VISITORS_GROUP, self.channel_name)
        await self.accept()
        await db(services.visitor_connected)(self.session)
        await self.send_json({
            'type': 'init',
            'session': await db(services.serialize_session)(self.session),
            'messages': await db(services.session_messages)(self.session),
            'admins_online': bool(await db(services.online_admins)()),
        })
        await self.relay_to(ADMINS_GROUP, {
            'type': 'session', 'session': await db(services.serialize_session)(self.session, True),
        })

    async def disconnect(self, code):
        """Marks the visitor offline and refreshes the admins' list."""
        if getattr(self, 'session', None) is None:
            return
        await self.channel_layer.group_discard(self.group, self.channel_name)
        await self.channel_layer.group_discard(VISITORS_GROUP, self.channel_name)
        await db(services.visitor_disconnected)(self.session)
        await self.relay_to(ADMINS_GROUP, {
            'type': 'session', 'session': await db(services.serialize_session)(self.session, True),
        })

    async def refresh_session(self):
        """Reloads the session from the database so dispatch results are visible."""
        self.session = await db(lambda: ChatSession.objects.select_related('admin').get(pk=self.session.pk))()
        return self.session

    async def receive_json(self, content, **kwargs):
        """Routes a visitor event by its `type`."""
        kind = content.get('type')
        if kind == 'message':
            await self.handle_message(str(content.get('text', '')).strip()[:4000])
        elif kind == 'typing':
            session = await self.refresh_session()
            if session.admin_id:
                await self.relay_to(admin_group(session.admin_id), {
                    'type': 'typing', 'token': str(session.token), 'who': 'visitor',
                    'is_typing': bool(content.get('is_typing')),
                })
        elif kind == 'heartbeat':
            await db(services.visitor_heartbeat)(self.session)

    async def handle_message(self, text):
        """Stores a visitor message, queues the session if needed and triggers dispatch."""
        if not text:
            return
        session = await self.refresh_session()
        message = await db(services.add_message)(session, ChatMessage.Sender.VISITOR, text)
        payload = {'type': 'message', 'token': str(session.token), 'message': services.serialize_message(message)}
        await self.relay_to(self.group, payload)
        enqueued = await db(services.enqueue)(session)
        if enqueued:
            session = await self.refresh_session()
        if session.admin_id:
            await self.relay_to(admin_group(session.admin_id), payload)
        await self.relay_to(ADMINS_GROUP, {
            'type': 'session', 'session': await db(services.serialize_session)(session, True),
        })
        await self.run_dispatch()
        if enqueued:
            await self.channel_layer.group_send(self.group, {'type': 'visitor_session'})

    async def visitor_session(self, event):
        """Channel event: send the visitor the fresh state of their session."""
        session = await self.refresh_session()
        await self.send_json({'type': 'session', 'session': await db(services.serialize_session)(session)})

    async def visitor_queue(self, event):
        """Channel event: refresh queue position for visitors still waiting."""
        session = await self.refresh_session()
        if session.status == ChatSession.Status.WAITING:
            await self.send_json({'type': 'session', 'session': await db(services.serialize_session)(session)})

    async def visitor_presence(self, event):
        """Channel event: tell the visitor whether any admin is online."""
        session = await self.refresh_session()
        await self.send_json({
            'type': 'presence',
            'admins_online': bool(await db(services.online_admins)()),
            'session': await db(services.serialize_session)(session),
        })


class AdminConsumer(ChatConsumerBase):
    """
    Socket of a chat admin at /ws/chat/admin/.

    Incoming: heartbeat, open, read, message, typing, take, close.
    Outgoing: init, presence, session, history, message, typing.
    """

    async def connect(self):
        """Accepts staff non-dealers, marks them online and sends lists of active, queued and closed chats."""
        self.user = self.scope['user']
        if not services.is_chat_admin(self.user):
            await self.close(code=4403)
            return
        self.group = admin_group(self.user.id)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.channel_layer.group_add(ADMINS_GROUP, self.channel_name)
        await self.accept()
        count = await db(services.admin_connected)(self.user)
        await self.send_json({
            'type': 'init',
            'me': {'id': self.user.id, 'name': services.admin_display_name(self.user)},
            'max_active': settings.CHAT_ADMIN_MAX_ACTIVE,
            'admins': await db(services.online_admins)(),
            'active': await db(self.serialize_many)(services.active_sessions_of(self.user.id)),
            'queue': await db(self.serialize_many)(services.waiting_sessions()),
            'closed': await db(self.serialize_many)(services.recent_closed_sessions()),
        })
        if count == 1:
            await self.broadcast_presence()
        await self.run_dispatch()

    async def disconnect(self, code):
        """Marks the admin offline on their last tab and schedules releasing their chats."""
        if getattr(self, 'group', None) is None:
            return
        await self.channel_layer.group_discard(self.group, self.channel_name)
        await self.channel_layer.group_discard(ADMINS_GROUP, self.channel_name)
        count = await db(services.admin_disconnected)(self.user)
        if count == 0:
            await self.broadcast_presence()
            asyncio.get_event_loop().create_task(self.release_after_grace())

    async def release_after_grace(self):
        """After CHAT_RELEASE_GRACE seconds, returns the chats of a still-offline admin to the queue."""
        await asyncio.sleep(settings.CHAT_RELEASE_GRACE)
        if await db(services.is_admin_online)(self.user.id):
            return
        released = await db(services.release_sessions)([self.user.id])
        for session in released:
            await self.broadcast_session(session)
        await self.run_dispatch()

    @staticmethod
    def serialize_many(queryset):
        """Serializes sessions with unread counters for the admin lists."""
        return [services.serialize_session(s, True) for s in queryset]

    async def get_session(self, token):
        """Loads a session by token with its admin, or None."""
        return await db(lambda: ChatSession.objects.select_related('admin').filter(token=token).first())()

    async def receive_json(self, content, **kwargs):
        """Routes an admin event by its `type`."""
        kind = content.get('type')
        if kind == 'heartbeat':
            await db(services.admin_heartbeat)(self.user)
            return
        session = await self.get_session(str(content.get('token', '')))
        if session is None:
            return
        if kind == 'open':
            await db(services.mark_read)(session)
            await self.send_json({
                'type': 'history', 'token': str(session.token),
                'session': await db(services.serialize_session)(session, True),
                'messages': await db(services.session_messages)(session),
            })
        elif kind == 'read':
            await db(services.mark_read)(session)
            await self.relay_to(ADMINS_GROUP, {
                'type': 'session', 'session': await db(services.serialize_session)(session, True),
            })
        elif kind == 'message':
            await self.handle_message(session, str(content.get('text', '')).strip()[:4000])
        elif kind == 'typing':
            if session.admin_id == self.user.id:
                await self.relay_to(visitor_group(session.token), {
                    'type': 'typing', 'who': 'admin', 'is_typing': bool(content.get('is_typing')),
                })
        elif kind == 'take':
            if await db(services.take)(session, self.user):
                session = await self.get_session(session.token)
                await self.broadcast_session(session, await db(services.session_messages)(session))
                await self.channel_layer.group_send(VISITORS_GROUP, {'type': 'visitor_queue'})
        elif kind == 'close':
            note = await db(services.close)(session, self.user, _('Чат завершён. Спасибо за обращение!'))
            if note:
                payload = {'type': 'message', 'token': str(session.token), 'message': services.serialize_message(note)}
                await self.relay_to(visitor_group(session.token), payload)
                session = await self.get_session(session.token)
                await self.broadcast_session(session, await db(services.session_messages)(session))
                await self.run_dispatch()

    async def handle_message(self, session, text):
        """Stores an admin reply to their own active chat and delivers it to the visitor."""
        if not text or session.status != ChatSession.Status.ACTIVE or session.admin_id != self.user.id:
            return
        message = await db(services.add_message)(session, ChatMessage.Sender.ADMIN, text, self.user)
        await db(services.mark_read)(session)
        payload = {'type': 'message', 'token': str(session.token), 'message': services.serialize_message(message)}
        await self.relay_to(visitor_group(session.token), payload)
        await self.relay_to(self.group, payload)
        await self.relay_to(ADMINS_GROUP, {
            'type': 'session', 'session': await db(services.serialize_session)(session, True),
        })
