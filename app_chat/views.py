from django.shortcuts import render


def chat_list(request):
    return render(request, 'app_chat/chat_list.html')
