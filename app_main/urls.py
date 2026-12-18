from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('requisites/', views.requisites, name='requisites'),
    path('reviews/', views.reviews, name='reviews'),
    path('services/', views.services, name='services'),
    path('service-detail/<slug:slug>/', views.service_detail, name='service_detail'),
    path('contacts/', views.contacts, name='contacts'),
    path('faq/', views.faq, name='faq'),
    path('gallery/', views.gallery, name='gallery'),
    path('categories/', views.categories, name='categories'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),
    path('product/<slug:slug>/', views.product, name='product'),
    path('dealers/', views.dealers, name='dealers'),
    path('dealer-cabinet/', views.dealer_cabinet, name='dealer_cabinet'),
    path('dealer-detail/<int:dealer_id>/', views.dealer_detail, name='dealer_detail'),
    path('contact/', views.contact_request, name='contact_request'),
]
