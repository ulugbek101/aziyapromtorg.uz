from django.urls import path

from . import views

urlpatterns = [
    path('chat-list/', views.chat_room, name='chat_list'),
    path('chat-detail/<uuid:token>/', views.chat_detail, name='chat_detail'),
    path('start/', views.start_chat, name='chat_start'),
]
