from datetime import date

import pytest

from apps.accounts.models import User
from apps.locations.models import District, Locality, Region
from apps.organizations.models import MedicalOrganization
from apps.registry.models import Patient


@pytest.fixture
def location(db):
    region = Region.objects.create(name="Тестовая область")
    district = District.objects.create(region=region, name="Тестовый район")
    return Locality.objects.create(district=district, name="Тестовый город")


@pytest.fixture
def organization(location):
    return MedicalOrganization.objects.create(name="Тестовая клиника", locality=location)


@pytest.fixture
def user(db):
    return User.objects.create_user(username="doctor", password="safe-test-password")


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username="outsider", password="safe-test-password")


@pytest.fixture
def patient(location, organization):
    return Patient.objects.create(
        iin="010101500001",
        last_name="Иванов",
        first_name="Иван",
        date_of_birth=date(2010, 1, 1),
        gender=Patient.Gender.MALE,
        locality=location,
        organization=organization,
    )
