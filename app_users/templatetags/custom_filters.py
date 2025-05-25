from django import template
from django.utils.timesince import timesince

register = template.Library()


@register.filter(name='timesince_now')
def timesince_now(value):
    if value:
        difference = timesince(value)
        if difference == '0 minutes ago':
            return 'now'
        return difference
    return ''
