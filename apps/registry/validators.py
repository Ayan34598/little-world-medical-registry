from django.core.exceptions import ValidationError


def validate_iin(value):
    if not value or len(value) != 12 or not value.isdigit():
        raise ValidationError("ИИН должен состоять ровно из 12 цифр.", code="invalid_iin")
