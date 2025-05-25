from django.urls import path

from . import views


urlpatterns = [
    path('chat-list/', views.chat_list, name='chat_list'),
    path('chat-detail/<str:ip>/', views.chat_detail, name='chat_detail'),
    path('initiate-user/', views.initiate_user, name='initiate_user')
]
