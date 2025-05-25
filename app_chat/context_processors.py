from typing import Dict, Optional

from django.http import HttpRequest

from .models import ChatSession, ChatMessage


def admin_context(request: HttpRequest) -> Dict[Optional[str], Optional[int]]:
    if request.user.is_staff:
        sessions_dict = {}

        for session in ChatSession.objects.exclude(fullname=None):
            messages = ChatMessage.objects.filter(session=session).values_list('content', flat=True)

            sessions_dict[session.ip] = {
                "ip": session.ip,
                "fullname": session.fullname if session.fullname else 'неизвестный пользователь',
                "last_online": session.last_online,
                "messages": list(messages.filter(is_read=True)),
                "unread_messages_count": messages.filter(is_read=False).count(),
            }

        return {
            "chat_data_list": sessions_dict,
        }

    return {}
