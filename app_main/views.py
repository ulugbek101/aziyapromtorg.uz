import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from app_main.models import Category, CompanyFeedback, Company, Product, Service
from .utils import get_usd_to_uzs_rate


def send_mail(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        phone_number = request.POST.get('phone_number')
        email = request.POST.get('email')
        subject = request.POST.get('subject')

        html_message = f"""
        <p><strong>ФИО:</strong> {fullname}</p>
        <p><strong>Номер телефона:</strong> {phone_number}</p>
        <p><strong>E-mail:</strong> {email}</p>
        <p><em>{subject}</em></p>
        """

        if all([fullname, phone_number, email, subject]):
            try:
                # Construct email
                msg = MIMEMultipart('alternative')
                msg['Subject'] = _('Обращение от: ') + fullname.title()
                msg['From'] = settings.DEFAULT_FROM_EMAIL
                msg['To'] = 'thedevu101@gmail.com'

                # Attach HTML body
                msg.attach(MIMEText(html_message, 'html'))

                # Send email using SMTP
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    server.starttls()
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                    server.sendmail(
                        settings.DEFAULT_FROM_EMAIL,
                        ['thedevu101@gmail.com'],
                        msg.as_string()
                    )

                messages.success(request, _("Сообщение было успешно отправлено команде, в скором времени мы с вами свяжемя"))
                return redirect("/#contactForm")
            except Exception as e:
                print("SMTP Error:", e)
                messages.error(request, _("Ошибка при отправке письма. Попробуйте позже."))
                return redirect("/#contactForm")
        else:
            messages.error(request, _('Все поля должны быть заполнены'))
            return redirect('/#contactForm')

    return redirect('/')


def index(request):
    context = {
        "products": Product.objects.order_by('-price', 'name')
    }
    return render(request, 'app_main/index.html', context)


def requisites(request):
    return render(request, 'app_main/requisites.html')


def reviews(request):
    if request.method == "POST":
        company_id = request.POST.get("company")
        fullname = request.POST.get("fullname")
        text = request.POST.get("text")
        print(request.POST)
        if company_id and fullname and text:
            messages.success(request, _("Отзыв отправлен, благодарим вас за ваше мнение"))
            feedback = CompanyFeedback.objects.create(
                company=Company.objects.get(id=company_id),
                fullname=fullname,
                text=text
            )
            feedback.save()
        else:
            messages.error(request, _("Форма заполнена неверно"))

        return redirect("reviews")

    return render(request, 'app_main/reviews.html')


def services(request):
    context = {
        'services': Service.objects.filter(company=Company.objects.filter(is_main_company=True).first())
    }
    return render(request, 'app_main/services.html', context)


def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug)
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
        "categories": Category.objects.all()
    }
    return render(request, 'app_main/categories.html', context)


def category_products(request, id):
    category = get_object_or_404(Category, id=id)
    all_products = Product.objects.filter(category=category)

    context = {
        "products": all_products,
        "category": category,
    }
    return render(request, 'app_main/category_products.html', context)


def product(request, slug):
    product_obj = get_object_or_404(Product, slug=slug)

    try:
        exchange_rate = get_usd_to_uzs_rate()
    except:
        exchange_rate = None

    context = {
        "product": product_obj,
        "value_uzs": round(float(exchange_rate) * float(
            product_obj.discount_price if product_obj.discount_price else product_obj.price)),
        "installment_uzs": round(
            float(exchange_rate) * float(product_obj.installement_price)) if product_obj.installement_price else 0
    }
    return render(request, 'app_main/product.html', context)


def dealers(request):
    all_dealers = Company.objects.all()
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
