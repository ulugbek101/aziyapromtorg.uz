from modeltranslation.translator import register, TranslationOptions

from .models import Company, Category, Product, ProductProperty, Service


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
        'slug',
    ]


@register(Product)
class ProductTranslationOption(TranslationOptions):
    fields = [
        'name',
        'slug',
        'description',
    ]


@register(ProductProperty)
class ProductPropertyTranslationOption(TranslationOptions):
    fields = [
        'key',
        'value',
    ]


@register(Service)
class ServiceTranslationOption(TranslationOptions):
    fields = [
        'name',
        'slug',
        'description',
    ]
