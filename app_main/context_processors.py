from typing import Dict, Optional

from django.http import HttpRequest
from django.utils import timezone

from app_main.models import Company


def dealer_context(request: HttpRequest) -> Dict[Optional[str], Optional[int]]:
    if request.user.is_authenticated and request.user.is_dealer:
        context = {}
        return context
    return {
        'current_year': timezone.now().year,
        'company': Company.objects.filter(is_main_company=True).first()
    }
