from datetime import date

import pytest
from django.urls import reverse

from apps.audit.models import AuditEvent
from apps.registry.models import PatientAssignment


@pytest.mark.django_db
def test_public_home_is_available(client):
    response = client.get(reverse("public_site:home"))
    assert response.status_code == 200
    assert "Маленький мир" in response.content.decode()


@pytest.mark.django_db
def test_patient_detail_is_hidden_from_outsider(client, other_user, patient):
    client.force_login(other_user)
    response = client.get(reverse("registry:patient-detail", args=(patient.pk,)))
    assert response.status_code == 404


@pytest.mark.django_db
def test_assigned_user_can_view_patient_and_event_is_audited(client, user, patient):
    PatientAssignment.objects.create(patient=patient, staff_user=user)
    client.force_login(user)
    response = client.get(reverse("registry:patient-detail", args=(patient.pk,)))
    assert response.status_code == 200
    assert patient.full_name in response.content.decode()
    assert AuditEvent.objects.filter(
        actor=user, patient=patient, action=AuditEvent.Action.VIEW
    ).exists()


@pytest.mark.django_db
def test_search_filters_by_last_name(client, user, patient, location, organization):
    second_patient = patient.__class__.objects.create(
        iin="020202500002",
        last_name="Петрова",
        first_name="Анна",
        date_of_birth=date(1990, 2, 2),
        gender=patient.Gender.FEMALE,
        locality=location,
        organization=organization,
    )
    PatientAssignment.objects.bulk_create(
        [
            PatientAssignment(patient=patient, staff_user=user),
            PatientAssignment(patient=second_patient, staff_user=user),
        ]
    )
    client.force_login(user)
    response = client.get(reverse("registry:patient-list"), {"last_name": "Иван"})
    content = response.content.decode()
    assert response.status_code == 200
    assert "Иванов" in content
    assert "Петрова" not in content
