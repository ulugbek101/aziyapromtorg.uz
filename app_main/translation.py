from modeltranslation.translator import register, TranslationOptions

from .models import Company, Category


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


@register(Category)
class CategoryTranslationOption(TranslationOptions):
    fields = [
        'name',
        'slug'
    ]
