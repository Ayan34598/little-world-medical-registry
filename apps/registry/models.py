import uuid
from datetime import date

from django.conf import settings
from django.db import models
from django.db.models import Q

from .validators import validate_iin


class Patient(models.Model):
    class Gender(models.TextChoices):
        MALE = "male", "Мужской"
        FEMALE = "female", "Женский"

    class Status(models.TextChoices):
        ACTIVE = "active", "Активная"
        ARCHIVED = "archived", "Архивная"
        DRAFT = "draft", "Черновик"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    iin = models.CharField("ИИН", max_length=12, unique=True, validators=(validate_iin,))
    last_name = models.CharField("Фамилия", max_length=100, db_index=True)
    first_name = models.CharField("Имя", max_length=100)
    middle_name = models.CharField("Отчество", max_length=100, blank=True)
    date_of_birth = models.DateField("Дата рождения", db_index=True)
    gender = models.CharField("Пол", max_length=10, choices=Gender.choices)
    phone = models.CharField("Телефон", max_length=32, blank=True)
    email = models.EmailField("Электронная почта", blank=True)
    locality = models.ForeignKey(
        "locations.Locality",
        on_delete=models.PROTECT,
        related_name="patients",
        verbose_name="Населенный пункт",
    )
    organization = models.ForeignKey(
        "organizations.MedicalOrganization",
        on_delete=models.PROTECT,
        related_name="patients",
        verbose_name="Медицинская организация",
        blank=True,
        null=True,
    )
    status = models.CharField(
        "Статус карточки", max_length=20, choices=Status.choices, default=Status.ACTIVE
    )
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Изменена", auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_patients",
        verbose_name="Создал",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ("last_name", "first_name", "date_of_birth")
        indexes = [
            models.Index(fields=("last_name", "date_of_birth"), name="patient_name_dob_idx"),
            models.Index(fields=("status", "updated_at"), name="patient_status_updated_idx"),
        ]
        permissions = [
            ("view_all_patients", "Может просматривать всех пациентов"),
            ("export_patients", "Может экспортировать данные пациентов"),
        ]
        verbose_name = "Пациент"
        verbose_name_plural = "Пациенты"

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return " ".join(
            part for part in (self.last_name, self.first_name, self.middle_name) if part
        )

    @property
    def age(self):
        today = date.today()
        return (
            today.year
            - self.date_of_birth.year
            - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        )

    @property
    def is_child(self):
        return self.age < 18

    @property
    def masked_iin(self):
        return f"******{self.iin[-6:]}"


class PatientAccountLink(models.Model):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name="account_link", verbose_name="Пациент"
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="patient_link",
        verbose_name="Учетная запись",
    )
    verified_at = models.DateTimeField("Подтверждено", blank=True, null=True)

    class Meta:
        verbose_name = "Доступ пациента"
        verbose_name_plural = "Доступ пациентов"

    def __str__(self):
        return f"{self.user} → {self.patient}"


class GuardianRelation(models.Model):
    class Relationship(models.TextChoices):
        MOTHER = "mother", "Мать"
        FATHER = "father", "Отец"
        GUARDIAN = "guardian", "Опекун"
        OTHER = "other", "Другой представитель"

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="guardians", verbose_name="Ребенок"
    )
    guardian = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="guardian_relations",
        verbose_name="Представитель",
    )
    relationship = models.CharField("Связь", max_length=20, choices=Relationship.choices)
    valid_from = models.DateField("Действует с", default=date.today)
    valid_until = models.DateField("Действует до", blank=True, null=True)
    is_verified = models.BooleanField("Подтверждено", default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("patient", "guardian"), name="unique_guardian_patient_relation"
            ),
            models.CheckConstraint(
                condition=Q(valid_until__isnull=True) | Q(valid_until__gte=models.F("valid_from")),
                name="guardian_valid_dates",
            ),
        ]
        verbose_name = "Законный представитель"
        verbose_name_plural = "Законные представители"

    def __str__(self):
        return f"{self.guardian} — {self.get_relationship_display()} {self.patient}"


class PatientAssignment(models.Model):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="assignments", verbose_name="Пациент"
    )
    staff_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="patient_assignments",
        verbose_name="Сотрудник",
    )
    valid_from = models.DateField("Назначен с", default=date.today)
    valid_until = models.DateField("Назначен до", blank=True, null=True)
    reason = models.CharField("Основание", max_length=255, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("patient", "staff_user"), name="unique_patient_staff_assignment"
            ),
            models.CheckConstraint(
                condition=Q(valid_until__isnull=True) | Q(valid_until__gte=models.F("valid_from")),
                name="assignment_valid_dates",
            ),
        ]
        verbose_name = "Назначение сотрудника"
        verbose_name_plural = "Назначения сотрудников"

    def __str__(self):
        return f"{self.staff_user} → {self.patient}"
