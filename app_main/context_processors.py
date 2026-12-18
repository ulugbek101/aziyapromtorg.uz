"""Template context shared by every public page."""
from django.utils import timezone

from app_main.models import Company


def site_context(request):
    """
    Adds the main company and the current year to every template.

    Example:
        >>> site_context(request)['company'].name
        'AZIYA PROM TORG'
    """
    return {
        'current_year': timezone.now().year,
        'company': Company.objects.filter(is_main_company=True).prefetch_related('service_set').first(),
    }
