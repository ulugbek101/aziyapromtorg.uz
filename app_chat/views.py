from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone

from app_chat.models import ChatSession


def chat_list(request):
    return render(request, 'app_chat/chat_list.html')


def initiate_user(request):
    ip = request.GET.get("ip")
    full_name = request.GET.get("fullName")

    if not ip or not full_name:
        return JsonResponse({"status": 400, "detail": "insufficient data"})

    session, created = ChatSession.objects.get_or_create(ip=ip)
    session.fullname = full_name
    session.last_online = timezone.now()
    session.save()

    return JsonResponse({
        "status": "ok",
        "details": {
            "ip": f"{session.ip}",
            "full_name": f"{session.fullname}",
        }
    })
