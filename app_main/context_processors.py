from typing import Dict, Optional

from django.http import HttpRequest
from django.utils import timezone

from app_main.models import Company


def dealer_context(request: HttpRequest) -> Dict[Optional[str], Optional[int]]:
    return {
        'current_year': timezone.now().year,
        'company': Company.objects.filter(is_main_company=True).prefetch_related('service_set').first()
    }
