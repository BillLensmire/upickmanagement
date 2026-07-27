from django.db import models

class ProductUnits(models.TextChoices):
    GRAM = 'GRAM', 'Gram'
    KILOGRAM = 'KILOGRAM', 'Kilogram'
    MILLILITER = 'MILLILITER', 'Milliliter'
    LITER = 'LITER', 'Liter'
    OUNCE = 'OUNCE', 'Ounce'
    QUART = 'QUART', 'Quart'
    GALLON = 'GALLON', 'Gallon'
    TWO_HALF_GALLON = 'TWO_HALF_GALLON', '2.5 Gallon'
    FIVE_GALLON = 'FIVE_GALLON', '5 Gallon'
    POUND = 'POUND', 'Pound'
    TON = 'TON', 'Ton'
    CUP = 'CUP', 'Cup'
    TABLESPOON = 'TABLESPOON', 'Tablespoon'
    TEASPOON = 'TEASPOON', 'Teaspoon'
    MULTIPLE = 'MULTIPLE', 'Multiple'

    def get_value(self, key):
        return getattr(self, key)
