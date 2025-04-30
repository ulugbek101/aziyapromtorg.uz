from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from app_main.models import Category


def index(request):
    return render(request, 'app_main/index.html')


def requisites(request):
    return render(request, 'app_main/requisites.html')


def reviews(request):
    return render(request, 'app_main/reviews.html')


def service_detail(request, service_id):
    services = {
        1: "Установка и демонтаж оборудования",
        2: "Импорт Хо. и Орг. техники",
        3: "Покрытия из высокпрочных материалов",
    }
    context = {
        'service_id': service_id,
        'service_name': services[service_id],
    }
    return render(request, 'app_main/service_detail.html', context)


def contacts(request):
    return render(request, 'app_main/contacts.html')


def faq(request):
    return render(request, 'app_main/faq.html')


def gallery(request):
    return render(request, 'app_main/gallery.html')


def categories(request):
    context = {
        "categories": Category.objects.all()
    }
    return render(request, 'app_main/categories.html', context)


def products(request):
    return render(request, 'app_main/products.html')


def product(request, slug):
    return render(request, 'app_main/product.html')


def dealers(request):
    return render(request, 'app_main/dealers.html')


@login_required(login_url='login')
def dealer_cabinet(request):
    if not request.user.is_dealer:
        return redirect('index')
    context = {
        'dealer_cabinet': True,
    }
    return render(request, 'app_main/dealer_cabinet.html', context)
