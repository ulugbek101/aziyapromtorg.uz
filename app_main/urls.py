from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('requisites/', views.requisites, name='requisites'),
    path('reviews/', views.reviews, name='reviews'),
    path('service-detail/<int:service_id>/', views.service_detail, name='service_detail'),
    path('contacts/', views.contacts, name='contacts'),
    path('faq/', views.faq, name='faq'),
    path('gallery/', views.gallery, name='gallery'),
    path('products/', views.products, name='products'),
    path('prices/', views.prices, name='prices'),
    path('dealers/', views.dealers, name='dealers'),
    path('dealer-cabinet/', views.dealer_cabinet, name='dealer_cabinet'),
]
