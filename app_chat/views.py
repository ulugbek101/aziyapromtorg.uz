from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required


from app_chat.models import ChatSession, ChatMessage, UnreadMessage


@login_required(login_url="login")
def chat_list(request):
    if not request.user.is_staff or not request.user.is_superuser:
        return redirect("index")
    return render(request, 'app_chat/chat_list.html')


@login_required(login_url="login")
def chat_detail(request, ip: str):
    if not request.user.is_staff or not request.user.is_superuser:
        return redirect("index")

    session = get_object_or_404(ChatSession, ip=ip)

    # session.unread_messages.all().delete()
    # session.save()

    all_messages = ChatMessage.objects.filter(session=session)
    # read_messages = all_messages.filter(is_read=True)
    # breakpoint()

    for message in all_messages:
        unread_message, created = UnreadMessage.objects.get_or_create(session=message.session, message=message)
        message.is_read = True

        unread_message.save()
        message.save()

    chat_data = {
        "ip": session.ip,
        "fullname": session.fullname if session.fullname else 'неизвестный пользователь',
        "last_online": session.last_online,
        "messages": all_messages,
        "unread_messages": session.unread_messages.all(),
    }

    context = {
        "chat_data": chat_data,
    }
    return render(request, 'app_chat/chat_detail.html', context)


def initiate_user(request):
    ip = request.GET.get("ip")
    full_name = request.GET.get("fullName")

    if not ip or not full_name:
        return JsonResponse({"status": 400, "detail": "Insufficient data"})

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
