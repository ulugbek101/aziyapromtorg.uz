from modeltranslation.translator import register, TranslationOptions

from .models import Company


@register(Company)
class CompanyTranslationOption(TranslationOptions):
    fields = [
        'short_description',
        'address',
        'description_1',
        'description_2',
        'description_3',
        'employee_study_description',
    ]
