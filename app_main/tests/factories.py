"""Small builders for test data shared by all apps' tests."""
import datetime

from django.contrib.auth import get_user_model

from app_main.models import Category, Company, Product, Service

User = get_user_model()


def make_user(username, password='pass12345', staff=True, dealer=False, superuser=False):
    """
    Creates a user; staff by default so it can open the admin.

    Example:
        >>> make_user('operator').is_staff
        True
    """
    return User.objects.create_user(
        username=username, email=f'{username}@example.com', password=password,
        is_staff=staff, is_dealer=dealer, is_superuser=superuser,
    )


def make_company(owner, name='AZIYA PROM TORG', main=True):
    """
    Creates a company owned by `owner`; the main company when `main` is True.

    Example:
        >>> make_company(make_user('admin')).is_main_company
        True
    """
    return Company.objects.create(
        owner=owner, name=name[:20], email='office@example.com', short_description='Metal goods',
        logo='companies/logo.png', established_date=datetime.date(2017, 1, 1), inn='305149545',
        address='Tashkent', phone_number='+998712097020', work_days=Company.WorkDays.MON_SAT,
        work_start_time=datetime.time(9, 0), work_end_time=datetime.time(18, 0), is_main_company=main,
    )


def make_product(company, name='Канат талевый', slug='kanat-talevyj', category=None):
    """
    Creates a product in `category` (created on demand) for `company`.

    Example:
        >>> make_product(company).slug
        'kanat-talevyj'
    """
    category = category or Category.objects.create(company=company, name='Канаты', slug='kanaty')
    return Product.objects.create(
        company=company, category=category, name=name, slug=slug, description='Стальной канат',
        in_stock=10, price='100.00',
    )


def make_service(company, name='Логистика', slug='logistika'):
    """
    Creates a service for `company`.

    Example:
        >>> make_service(company).slug
        'logistika'
    """
    return Service.objects.create(company=company, name=name, slug=slug, description='Доставка грузов')
