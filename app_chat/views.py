"""HTTP views of the live chat: the admin page and the visitor session bootstrap."""
import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import ChatSession
from .services import is_chat_admin


@login_required(login_url='login')
def chat_room(request):
    """
    Admin chat page; dealers and anonymous users are redirected away.

    Example:
        GET /ru/chat/chat-list/?token=<session token>
    """
    if not is_chat_admin(request.user):
        return redirect('index')
    context = {
        'open_token': request.GET.get('token', ''),
    }
    return render(request, 'app_chat/chat.html', context)


@login_required(login_url='login')
def chat_detail(request, token):
    """
    Legacy link to one chat; redirects to the chat page with the token in the query string.

    Example:
        GET /ru/chat/chat-detail/<token>/
    """
    return redirect(f"{reverse('chat_list')}?token={token}")


@csrf_exempt
@require_POST
def start_chat(request):
    """
    Creates or resumes a visitor session and returns its token, name and status as JSON.

    Example:
        POST /ru/chat/start/ {"fullname": "Иван Петров", "token": ""}
    """
    try:
        payload = json.loads(request.body or b'{}')
    except ValueError:
        payload = {}
    fullname = str(payload.get('fullname', '')).strip()[:100]
    token = str(payload.get('token', '')).strip()

    session = None
    if token:
        session = ChatSession.objects.filter(token=token).first()
    if session is None:
        if len(fullname) < 3:
            return JsonResponse({'detail': _('Необходимо минимум 3 символа')}, status=400)
        session = ChatSession.objects.create(fullname=fullname)
    elif fullname and fullname != session.fullname:
        session.fullname = fullname
        session.save(update_fields=['fullname', 'updated'])

    return JsonResponse({'token': str(session.token), 'fullname': session.fullname, 'status': session.status})
