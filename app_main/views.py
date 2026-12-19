"""Public site views."""
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from app_main.models import Category, CompanyFeedback, Company, Product, Service
from .seo import localized_slug, slug_lookup
from .utils import get_usd_to_uzs_rate
from .services import ContactRequest, RateLimited, client_ip, send_contact_request


def index(request):
    """
    Home page with products, FAQ and the contact form.

    Example:
        GET /ru/
    """
    context = {
        "products": Product.objects.prefetch_related('productphoto_set').order_by('-price', 'name')
    }
    return render(request, 'app_main/index.html', context)


def requisites(request):
    """
    Company requisites page.

    Example:
        GET /ru/requisites/
    """
    return render(request, 'app_main/requisites.html')


def reviews(request):
    """
    Reviews page; a valid POST stores a company review awaiting moderation.

    Example:
        POST /ru/reviews/ with company, fullname and text.
    """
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
    """
    List of the main company services.

    Example:
        GET /ru/services/
    """
    context = {
        'services': Service.objects.filter(
            company=Company.objects.filter(is_main_company=True).first()
        ).prefetch_related('servicephoto_set')
    }
    return render(request, 'app_main/services.html', context)


def service_detail(request, slug):
    """
    One service with its photos.

    Example:
        GET /ru/services/logistics/
    """
    service = get_object_or_404(Service.objects.prefetch_related('servicephoto_set'), slug_lookup(slug))
    if localized_slug(service) != slug:
        return redirect(service, permanent=True)
    context = {
        'service': service,
    }
    return render(request, 'app_main/service_detail.html', context)


def contacts(request):
    """
    Contacts page with the map.

    Example:
        GET /ru/contacts/
    """
    return render(request, 'app_main/contacts.html')


def faq(request):
    """
    Questions and answers page.

    Example:
        GET /ru/faq/
    """
    return render(request, 'app_main/faq.html')


def gallery(request):
    """
    Certificate gallery page.

    Example:
        GET /ru/gallery/
    """
    return render(request, 'app_main/gallery.html')


def categories(request):
    """
    All categories with their product counts.

    Example:
        GET /ru/categories/
    """
    context = {
        "categories": Category.objects.annotate(product_count=Count('product'))
    }
    return render(request, 'app_main/categories.html', context)


def category_products(request, slug):
    """
    Products of one category.

    Example:
        GET /ru/categories/ropes/
    """
    category = get_object_or_404(Category, slug_lookup(slug))
    if localized_slug(category) != slug:
        return redirect(category, permanent=True)
    all_products = Product.objects.filter(category=category).prefetch_related('productphoto_set')

    context = {
        "products": all_products,
        "category": category,
    }
    return render(request, 'app_main/category_products.html', context)


def product(request, slug):
    """
    One product with properties, photos and the price converted to UZS; a slug from another
    language redirects to the current one.

    Example:
        GET /ru/product/kanat-talevyj/
    """
    product_obj = get_object_or_404(
        Product.objects.prefetch_related('productphoto_set', 'productproperty_set'),
        slug_lookup(slug),
    )
    if localized_slug(product_obj) != slug:
        return redirect(product_obj, permanent=True)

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
    """
    List of dealer companies.

    Example:
        GET /ru/dealers/
    """
    all_dealers = Company.objects.exclude(is_main_company=True)
    context = {
        "dealers": all_dealers,
    }
    return render(request, 'app_main/dealers.html', context)


@login_required(login_url='login')
def dealer_cabinet(request):
    """
    Dealer cabinet page; non-dealers are sent to the home page.

    Example:
        GET /ru/dealer-cabinet/
    """
    if not request.user.is_dealer:
        return redirect('index')
    context = {
        'dealer_cabinet': True,
    }
    return render(request, 'app_main/dealer_cabinet.html', context)


def dealer_detail(request, dealer_id):
    """
    One dealer company profile.

    Example:
        GET /ru/dealer-detail/3/
    """
    dealer = get_object_or_404(Company, id=dealer_id)
    context = {
        'dealer': dealer,
    }
    return render(request, 'app_main/dealer_detail.html', context)


@require_POST
def contact_request(request):
    """
    Accepts the contact form as JSON and mails it to the main company; returns JSON {"ok": true}.

    Example:
        >>> client.post('/ru/contact/', payload_json, content_type='application/json').json()
        {'ok': True}
    """
    try:
        payload = json.loads(request.body or b'{}')
    except ValueError:
        payload = {}
    form = ContactRequest.from_payload(payload)
    if form.errors:
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)
    try:
        send_contact_request(form, client_ip(request))
    except RateLimited:
        return JsonResponse({'ok': False, 'detail': str(_('Слишком много заявок, попробуйте позже'))}, status=429)
    except Exception:
        detail = str(_('Не удалось отправить письмо, попробуйте позже'))
        return JsonResponse({'ok': False, 'detail': detail}, status=502)
    return JsonResponse({'ok': True})
