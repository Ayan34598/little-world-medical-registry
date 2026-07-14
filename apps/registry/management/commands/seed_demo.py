from datetime import date
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.locations.models import District, Locality, Region
from apps.medical_records.models import (
    Diagnosis,
    Measurement,
    PatientDiagnosis,
    RehabilitationCenter,
    RehabilitationEpisode,
    VosoritideCourse,
)
from apps.organizations.models import MedicalOrganization
from apps.registry.models import Patient


class Command(BaseCommand):
    help = "Создает синтетические данные для локального просмотра интерфейса."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="preview")
        parser.add_argument("--password", required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        if settings.APP_ENV == "production":
            raise CommandError("Демонстрационные данные запрещены в production.")

        user, _ = User.objects.get_or_create(
            username=options["username"],
            defaults={"first_name": "Демо", "last_name": "Администратор"},
        )
        user.is_staff = True
        user.is_superuser = True
        user.set_password(options["password"])
        user.save()

        region, _ = Region.objects.get_or_create(name="Карагандинская")
        district, _ = District.objects.get_or_create(region=region, name="Городской округ")
        locality, _ = Locality.objects.get_or_create(
            district=district,
            name="Караганда",
            defaults={"kind": Locality.Kind.CITY},
        )
        organization, _ = MedicalOrganization.objects.get_or_create(
            name="Областной медицинский центр",
            locality=locality,
            defaults={"address": "Синтетический адрес для демонстрации"},
        )
        diagnosis, _ = Diagnosis.objects.get_or_create(
            name="Ахондроплазия", defaults={"code": "DEMO-A01"}
        )
        center, _ = RehabilitationCenter.objects.get_or_create(
            name="Центр поддержки «Жарқын»", locality=locality
        )

        patients = [
            ("100101500001", "Алимова", "София", date(2014, 1, 10), Patient.Gender.FEMALE),
            ("950515300002", "Беков", "Данияр", date(1995, 5, 15), Patient.Gender.MALE),
            ("120920500003", "Серикова", "Аяна", date(2012, 9, 20), Patient.Gender.FEMALE),
        ]
        for index, (iin, last_name, first_name, born, gender) in enumerate(patients):
            patient, _ = Patient.objects.get_or_create(
                iin=iin,
                defaults={
                    "last_name": last_name,
                    "first_name": first_name,
                    "date_of_birth": born,
                    "gender": gender,
                    "locality": locality,
                    "organization": organization,
                    "created_by": user,
                },
            )
            PatientDiagnosis.objects.get_or_create(
                patient=patient,
                diagnosis=diagnosis,
                diagnosed_at=date(2023, 3, 15),
                defaults={"author": user},
            )
            Measurement.objects.get_or_create(
                patient=patient,
                measured_at=date(2026, 6, 1),
                defaults={
                    "height_cm": Decimal("118.50") + index,
                    "weight_kg": Decimal("28.20") + index,
                    "author": user,
                },
            )
            RehabilitationEpisode.objects.get_or_create(
                patient=patient,
                center=center,
                start_date=date(2026, 4, 1),
                defaults={"end_date": date(2026, 4, 14), "outcome": "Курс завершен"},
            )
            if patient.is_child:
                VosoritideCourse.objects.get_or_create(
                    patient=patient,
                    start_date=date(2025, 11, 1),
                    defaults={"status": VosoritideCourse.Status.ACTIVE},
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Демо готово. Вход: {options['username']}. "
                "Создано только синтетическое содержимое."
            )
        )
