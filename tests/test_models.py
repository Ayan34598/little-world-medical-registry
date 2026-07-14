from datetime import date

import pytest
from django.core.exceptions import ValidationError

from apps.registry.models import Patient


@pytest.mark.django_db
def test_iin_requires_exactly_twelve_digits(location):
    patient = Patient(
        iin="123ABC",
        last_name="Тестов",
        first_name="Тест",
        date_of_birth=date(2000, 1, 1),
        gender=Patient.Gender.MALE,
        locality=location,
    )

    with pytest.raises(ValidationError) as error:
        patient.full_clean()

    assert "iin" in error.value.message_dict


@pytest.mark.django_db
def test_iin_is_masked(patient):
    assert patient.masked_iin == "******500001"
