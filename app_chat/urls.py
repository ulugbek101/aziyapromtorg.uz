from django.urls import path

from . import views


urlpatterns = [
    path('chat-list/', views.chat_list, name='chat_list'),
    path('initiate-user/', views.initiate_user, name='initiate_user')
]
