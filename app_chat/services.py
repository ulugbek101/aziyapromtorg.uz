"""Chat domain logic: presence in Redis, queue, dispatch and serialization."""
import json

import redis
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count
from django.utils import timezone

from .models import ChatMessage, ChatSession

ADMINS_HASH = 'chat:admins'
ADMIN_PRESENCE_KEY = 'chat:admin:{id}:presence'
VISITOR_PRESENCE_KEY = 'chat:visitor:{token}:presence'

_redis = None


def get_redis():
    """
    Returns a shared Redis client for presence keys.

    Example:
        >>> get_redis().ping()
        True
    """
    global _redis
    if _redis is None:
        _redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


def admin_display_name(user):
    """
    Returns the name shown to visitors and colleagues for an admin.

    Example:
        >>> admin_display_name(user)
        'Ulugbek'
    """
    return user.get_full_name() or user.username


def is_chat_admin(user):
    """
    Tells whether a user may serve the live chat: staff, but not a dealer.

    Example:
        >>> is_chat_admin(request.user)
        True
    """
    return user.is_authenticated and user.is_staff and not getattr(user, 'is_dealer', False)


def admin_connected(user):
    """
    Registers one more open admin connection and returns the new count.

    Example:
        >>> admin_connected(user)
        1
    """
    r = get_redis()
    key = ADMIN_PRESENCE_KEY.format(id=user.id)
    count = r.incr(key)
    r.expire(key, settings.CHAT_PRESENCE_TTL)
    r.hset(ADMINS_HASH, user.id, json.dumps({'id': user.id, 'name': admin_display_name(user)}))
    return count


def admin_heartbeat(user):
    """
    Keeps the admin's presence key alive.

    Example:
        >>> admin_heartbeat(user)
    """
    get_redis().expire(ADMIN_PRESENCE_KEY.format(id=user.id), settings.CHAT_PRESENCE_TTL)


def admin_disconnected(user):
    """
    Drops one admin connection and returns how many are still open.

    Example:
        >>> admin_disconnected(user)
        0
    """
    r = get_redis()
    key = ADMIN_PRESENCE_KEY.format(id=user.id)
    count = r.decr(key)
    if count <= 0:
        r.delete(key)
        r.hdel(ADMINS_HASH, user.id)
        return 0
    return count


def is_admin_online(admin_id):
    """
    Tells whether an admin has a live presence key.

    Example:
        >>> is_admin_online(3)
        False
    """
    return admin_id is not None and bool(get_redis().exists(ADMIN_PRESENCE_KEY.format(id=admin_id)))


def online_admins():
    """
    Returns online admins as dicts, pruning entries whose presence expired.

    Example:
        >>> online_admins()
        [{'id': 1, 'name': 'admin'}]
    """
    r = get_redis()
    result = []
    for admin_id, raw in r.hgetall(ADMINS_HASH).items():
        if r.exists(ADMIN_PRESENCE_KEY.format(id=admin_id)):
            result.append(json.loads(raw))
        else:
            r.hdel(ADMINS_HASH, admin_id)
    return sorted(result, key=lambda a: a['name'].lower())


def visitor_connected(session):
    """
    Marks a visitor online and stamps the session's last_online.

    Example:
        >>> visitor_connected(session)
    """
    get_redis().set(VISITOR_PRESENCE_KEY.format(token=session.token), 1, ex=settings.CHAT_PRESENCE_TTL)
    ChatSession.objects.filter(pk=session.pk).update(last_online=timezone.now())


def visitor_heartbeat(session):
    """
    Keeps the visitor's presence key alive.

    Example:
        >>> visitor_heartbeat(session)
    """
    get_redis().expire(VISITOR_PRESENCE_KEY.format(token=session.token), settings.CHAT_PRESENCE_TTL)


def visitor_disconnected(session):
    """
    Marks a visitor offline.

    Example:
        >>> visitor_disconnected(session)
    """
    get_redis().delete(VISITOR_PRESENCE_KEY.format(token=session.token))
    ChatSession.objects.filter(pk=session.pk).update(last_online=timezone.now())


def is_visitor_online(session):
    """
    Tells whether the visitor of a session has an open chat widget.

    Example:
        >>> is_visitor_online(session)
        True
    """
    return bool(get_redis().exists(VISITOR_PRESENCE_KEY.format(token=session.token)))


def serialize_message(message):
    """
    Converts a ChatMessage into the JSON shape both chat clients render.

    Example:
        >>> serialize_message(message)['sender']
        'visitor'
    """
    return {
        'id': message.id,
        'sender': message.sender_type,
        'admin': admin_display_name(message.admin) if message.admin_id and message.admin else None,
        'text': message.content,
        'created': message.created.isoformat(),
        'is_read': message.is_read,
    }


def unread_count(session):
    """
    Counts visitor messages the admin has not read yet.

    Example:
        >>> unread_count(session)
        2
    """
    return session.messages.filter(sender_type=ChatMessage.Sender.VISITOR, is_read=False).count()


def queue_position(session):
    """
    Returns the 1-based position of a waiting session in the queue, else None.

    Example:
        >>> queue_position(session)
        1
    """
    if session.status != ChatSession.Status.WAITING or session.queued_at is None:
        return None
    ahead = ChatSession.objects.filter(status=ChatSession.Status.WAITING, queued_at__lt=session.queued_at).count()
    return ahead + 1


def serialize_session(session, with_unread=False):
    """
    Converts a ChatSession into the JSON shape both chat clients render.

    Example:
        >>> serialize_session(session)['status']
        'waiting'
    """
    admin = None
    if session.admin_id and session.admin:
        admin = {
            'id': session.admin_id,
            'name': admin_display_name(session.admin),
            'online': is_admin_online(session.admin_id),
        }
    data = {
        'token': str(session.token),
        'fullname': session.fullname,
        'status': session.status,
        'admin': admin,
        'queue_position': queue_position(session),
        'queued_at': session.queued_at.isoformat() if session.queued_at else None,
        'last_online': session.last_online.isoformat() if session.last_online else None,
        'visitor_online': is_visitor_online(session),
    }
    if with_unread:
        data['unread'] = unread_count(session)
        last = session.messages.order_by('-created').first()
        data['last_message'] = serialize_message(last) if last else None
    return data


def session_messages(session):
    """
    Returns the full serialized history of a session.

    Example:
        >>> len(session_messages(session))
        3
    """
    return [serialize_message(m) for m in session.messages.select_related('admin')]


def waiting_sessions():
    """
    Returns the queue, oldest obращение first.

    Example:
        >>> waiting_sessions().count()
        0
    """
    return ChatSession.objects.filter(status=ChatSession.Status.WAITING).order_by('queued_at')


def active_sessions_of(admin_id):
    """
    Returns the sessions an admin is serving right now.

    Example:
        >>> active_sessions_of(1).count()
        1
    """
    return ChatSession.objects.filter(status=ChatSession.Status.ACTIVE, admin_id=admin_id).select_related('admin')


def recent_closed_sessions(limit=30):
    """
    Returns recently closed sessions for the admin sidebar.

    Example:
        >>> recent_closed_sessions(5).count()
        5
    """
    closed = ChatSession.objects.filter(status=ChatSession.Status.CLOSED)
    return closed.select_related('admin').order_by('-closed_at')[:limit]


def add_message(session, sender_type, text, admin=None):
    """
    Stores a message and returns it.

    Example:
        >>> add_message(session, ChatMessage.Sender.VISITOR, 'Здравствуйте').id
        10
    """
    return ChatMessage.objects.create(session=session, sender_type=sender_type, content=text, admin=admin)


def mark_read(session):
    """
    Marks all visitor messages of a session as read by the admin.

    Example:
        >>> mark_read(session)
    """
    session.messages.filter(sender_type=ChatMessage.Sender.VISITOR, is_read=False).update(is_read=True)


def enqueue(session):
    """
    Puts a session into the queue if it is not already served, returns True when it changed.

    Example:
        >>> enqueue(session)
        True
    """
    if session.status in (ChatSession.Status.WAITING, ChatSession.Status.ACTIVE):
        return False
    session.status = ChatSession.Status.WAITING
    session.queued_at = timezone.now()
    session.admin = None
    session.assigned_at = None
    session.closed_at = None
    session.save(update_fields=['status', 'queued_at', 'admin', 'assigned_at', 'closed_at', 'updated'])
    return True


def release_sessions(admin_ids=None):
    """
    Returns active sessions of offline admins (or the given admins) to the front of the queue.

    Example:
        >>> [s.fullname for s in release_sessions([3])]
        ['Иван']
    """
    qs = ChatSession.objects.filter(status=ChatSession.Status.ACTIVE)
    if admin_ids is None:
        online_ids = [a['id'] for a in online_admins()]
        qs = qs.exclude(admin_id__in=online_ids)
    else:
        qs = qs.filter(admin_id__in=admin_ids)
    released = list(qs)
    for session in released:
        session.status = ChatSession.Status.WAITING
        session.queued_at = session.queued_at or timezone.now()
        session.admin = None
        session.assigned_at = None
        session.save(update_fields=['status', 'queued_at', 'admin', 'assigned_at', 'updated'])
    return released


def dispatch():
    """
    Assigns waiting sessions to free online admins and returns the assigned sessions.

    Example:
        >>> [s.admin.username for s in dispatch()]
        ['admin']
    """
    assigned = []
    with transaction.atomic():
        online_ids = [a['id'] for a in online_admins()]
        if not online_ids:
            return assigned
        load = {
            row['admin_id']: row['n']
            for row in ChatSession.objects.filter(status=ChatSession.Status.ACTIVE, admin_id__in=online_ids)
            .values('admin_id').annotate(n=Count('id'))
        }
        admins = {u.id: u for u in get_user_model().objects.filter(id__in=online_ids)}
        for session in waiting_sessions().select_for_update(skip_locked=True):
            free = [i for i in online_ids if load.get(i, 0) < settings.CHAT_ADMIN_MAX_ACTIVE]
            if not free:
                break
            admin_id = min(free, key=lambda i: (load.get(i, 0), i))
            session.admin = admins[admin_id]
            session.status = ChatSession.Status.ACTIVE
            session.assigned_at = timezone.now()
            session.save(update_fields=['status', 'admin', 'assigned_at', 'updated'])
            load[admin_id] = load.get(admin_id, 0) + 1
            assigned.append(session)
    return assigned


def take(session, admin):
    """
    Lets an admin pull a waiting session to themselves if they have capacity; returns True on success.

    Example:
        >>> take(session, request.user)
        True
    """
    with transaction.atomic():
        session = ChatSession.objects.select_for_update().get(pk=session.pk)
        if session.status != ChatSession.Status.WAITING:
            return False
        if active_sessions_of(admin.id).count() >= settings.CHAT_ADMIN_MAX_ACTIVE:
            return False
        session.admin = admin
        session.status = ChatSession.Status.ACTIVE
        session.assigned_at = timezone.now()
        session.save(update_fields=['status', 'admin', 'assigned_at', 'updated'])
        return True


def close(session, admin, note):
    """
    Closes an active session served by this admin; returns the system message added, or None.

    Example:
        >>> close(session, request.user, 'Чат завершён').sender_type
        'system'
    """
    if session.status != ChatSession.Status.ACTIVE or session.admin_id != admin.id:
        return None
    session.status = ChatSession.Status.CLOSED
    session.closed_at = timezone.now()
    session.save(update_fields=['status', 'closed_at', 'updated'])
    return add_message(session, ChatMessage.Sender.SYSTEM, note)
