"""Business helpers for the public site: the contact form mailing."""
import re
from dataclasses import dataclass, field

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

from .models import Company

PHONE_RE = re.compile(r'^\+?[\d\s()-]{7,20}$')


class RateLimited(Exception):
    """Raised when one client sends more contact requests per hour than allowed."""


@dataclass
class ContactRequest:
    """
    A validated contact form submission.

    Example:
        >>> form = ContactRequest.from_payload({'fullName': 'Иван', 'phoneNumber': '+998901234567',
        ...                                     'email': 'ivan@example.com', 'message': 'Нужен канат'})
        >>> form.errors
        {}
    """

    fullname: str = ''
    phone: str = ''
    email: str = ''
    message: str = ''
    errors: dict = field(default_factory=dict)

    @classmethod
    def from_payload(cls, payload):
        """Builds the request from a JSON payload and fills `errors` for invalid fields."""
        form = cls(
            fullname=str(payload.get('fullName', '')).strip()[:100],
            phone=str(payload.get('phoneNumber', '')).strip()[:20],
            email=str(payload.get('email', '')).strip()[:150],
            message=str(payload.get('message', '')).strip()[:4000],
        )
        if len(form.fullname) < 2:
            form.errors['fullName'] = _('Укажите имя')
        if not PHONE_RE.match(form.phone):
            form.errors['phoneNumber'] = _('Укажите корректный номер телефона')
        try:
            validate_email(form.email)
        except ValidationError:
            form.errors['email'] = _('Укажите корректный e-mail')
        if len(form.message) < 5:
            form.errors['message'] = _('Опишите ваш вопрос')
        return form


def client_ip(request):
    """Returns the visitor IP, honouring the first X-Forwarded-For hop behind nginx."""
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR', '')


def send_contact_request(form, ip):
    """
    Mails the contact request to the main company, limiting one IP to CONTACT_FORM_RATE_LIMIT letters an hour.

    Example:
        >>> send_contact_request(form, '203.0.113.5')
    """
    key = f'contact-form:{ip}'
    sent = cache.get(key, 0)
    if sent >= settings.CONTACT_FORM_RATE_LIMIT:
        raise RateLimited()
    company = Company.objects.filter(is_main_company=True).only('name', 'email').first()
    recipient = company.email if company and company.email else settings.EMAIL_HOST_USER
    body = _(
        'Новая заявка с сайта aziyapromtorg.uz\n\n'
        'Имя: {name}\nТелефон: {phone}\nE-mail: {email}\n\nСообщение:\n{message}\n'
    ).format(name=form.fullname, phone=form.phone, email=form.email, message=form.message)
    EmailMessage(
        subject=f'[aziyapromtorg.uz] {_("Заявка с сайта")}: {form.fullname}',
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
        reply_to=[form.email],
    ).send()
    cache.set(key, sent + 1, 3600)
