from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.translation import gettext_lazy as _

from app_main.models import Category, CompanyFeedback, Company, Product, Service
from .utils import get_usd_to_uzs_rate


def index(request):
    context = {
        "products": Product.objects.prefetch_related('productphoto_set').order_by('-price', 'name')
    }
    return render(request, 'app_main/index.html', context)


def requisites(request):
    return render(request, 'app_main/requisites.html')


def reviews(request):
    if request.method == "POST":
        company_id = request.POST.get("company")
        fullname = request.POST.get("fullname")
        text = request.POST.get("text")
        if company_id and fullname and text:
            messages.success(request, _("Отзыв отправлен, благодарим вас за ваше мнение"))
            CompanyFeedback.objects.create(
                company=Company.objects.get(id=company_id),
                fullname=fullname,
                text=text
            )
        else:
            messages.error(request, _("Форма заполнена неверно"))

        return redirect("reviews")

    return render(request, 'app_main/reviews.html')


def services(request):
    context = {
        'services': Service.objects.filter(
            company=Company.objects.filter(is_main_company=True).first()
        ).prefetch_related('servicephoto_set')
    }
    return render(request, 'app_main/services.html', context)


def service_detail(request, slug):
    service = get_object_or_404(Service.objects.prefetch_related('servicephoto_set'), slug=slug)
    context = {
        'service': service,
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
        "categories": Category.objects.annotate(product_count=Count('product'))
    }
    return render(request, 'app_main/categories.html', context)


def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    all_products = Product.objects.filter(category=category).prefetch_related('productphoto_set')

    context = {
        "products": all_products,
        "category": category,
    }
    return render(request, 'app_main/category_products.html', context)


def product(request, slug):
    product_obj = get_object_or_404(
        Product.objects.prefetch_related('productphoto_set', 'productproperty_set'),
        slug=slug,
    )

    try:
        exchange_rate = get_usd_to_uzs_rate()
    except Exception:
        exchange_rate = None

    value_uzs = None
    installment_uzs = 0
    if exchange_rate:
        value_uzs = round(float(exchange_rate) * float(
            product_obj.discount_price if product_obj.discount_price else product_obj.price
        ))
        if product_obj.installement_price:
            installment_uzs = round(float(exchange_rate) * float(product_obj.installement_price))

    context = {
        "product": product_obj,
        "value_uzs": value_uzs,
        "installment_uzs": installment_uzs,
    }
    return render(request, 'app_main/product.html', context)


def dealers(request):
    all_dealers = Company.objects.exclude(is_main_company=True)
    context = {
        "dealers": all_dealers,
    }
    return render(request, 'app_main/dealers.html', context)


@login_required(login_url='login')
def dealer_cabinet(request):
    if not request.user.is_dealer:
        return redirect('index')
    context = {
        'dealer_cabinet': True,
    }
    return render(request, 'app_main/dealer_cabinet.html', context)


def dealer_detail(request, dealer_id):
    dealer = get_object_or_404(Company, id=dealer_id)
    context = {
        'dealer': dealer,
    }
    return render(request, 'app_main/dealer_detail.html', context)
