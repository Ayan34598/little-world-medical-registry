from datetime import date, timedelta

import pytest
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command

from apps.accounts.roles import DOCTORS, REGISTRARS
from apps.registry.models import GuardianRelation, PatientAccountLink, PatientAssignment
from apps.registry.services import can_manage_patients, visible_patients_for


@pytest.mark.django_db
def test_unassigned_user_cannot_see_patient(other_user, patient):
    assert not visible_patients_for(other_user).filter(pk=patient.pk).exists()


@pytest.mark.django_db
def test_assigned_staff_can_see_patient(user, patient):
    PatientAssignment.objects.create(patient=patient, staff_user=user)
    assert visible_patients_for(user).filter(pk=patient.pk).exists()


@pytest.mark.django_db
def test_linked_patient_can_see_own_record(user, patient):
    PatientAccountLink.objects.create(patient=patient, user=user)
    assert visible_patients_for(user).filter(pk=patient.pk).exists()


@pytest.mark.django_db
def test_only_verified_active_guardian_can_see_child(user, patient):
    relation = GuardianRelation.objects.create(
        patient=patient,
        guardian=user,
        relationship=GuardianRelation.Relationship.MOTHER,
        is_verified=False,
    )
    assert not visible_patients_for(user).filter(pk=patient.pk).exists()

    relation.is_verified = True
    relation.valid_until = date.today() + timedelta(days=30)
    relation.save()
    assert visible_patients_for(user).filter(pk=patient.pk).exists()


@pytest.mark.django_db
def test_registrar_can_see_all_patients(user, patient):
    group = Group.objects.create(name=REGISTRARS)
    user.groups.add(group)
    assert visible_patients_for(user).filter(pk=patient.pk).exists()


@pytest.mark.django_db
def test_bootstrap_roles_keeps_patient_management_with_registrars(user):
    call_command("bootstrap_roles")
    doctor_group = Group.objects.get(name=DOCTORS)
    registrar_group = Group.objects.get(name=REGISTRARS)
    add_patient = Permission.objects.get(codename="add_patient")

    assert add_patient not in doctor_group.permissions.all()
    assert add_patient in registrar_group.permissions.all()

    user.groups.add(doctor_group)
    assert not can_manage_patients(user)

    user.groups.add(registrar_group)
    assert can_manage_patients(user)
