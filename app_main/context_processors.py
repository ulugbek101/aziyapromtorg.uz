from typing import Dict, Optional

from django.http import HttpRequest


def dealer_context(request: HttpRequest) -> Dict[Optional[str], Optional[int]]:
    if request.user.is_authenticated and request.user.is_dealer:
        context = {}
        return context
    return {}
