from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Diagnosis(models.Model):
    code = models.CharField("Код", max_length=30, unique=True, blank=True, null=True)
    name = models.CharField("Название", max_length=255, unique=True)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Диагноз"
        verbose_name_plural = "Диагнозы"

    def __str__(self):
        return f"{self.code} — {self.name}" if self.code else self.name


class PatientDiagnosis(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активный"
        RESOLVED = "resolved", "Завершен"
        SUSPECTED = "suspected", "Подозрение"

    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="diagnosis_records",
        verbose_name="Пациент",
    )
    diagnosis = models.ForeignKey(
        Diagnosis, on_delete=models.PROTECT, related_name="patient_records", verbose_name="Диагноз"
    )
    diagnosed_at = models.DateField("Дата установления")
    status = models.CharField(
        "Статус", max_length=20, choices=Status.choices, default=Status.ACTIVE
    )
    note = models.TextField("Примечание", blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="authored_diagnoses",
        verbose_name="Автор",
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-diagnosed_at", "diagnosis__name")
        indexes = [models.Index(fields=("patient", "status"), name="patient_diag_status_idx")]
        verbose_name = "Диагноз пациента"
        verbose_name_plural = "Диагнозы пациентов"

    def __str__(self):
        return f"{self.patient}: {self.diagnosis}"


class RehabilitationCenter(models.Model):
    name = models.CharField("Название", max_length=255)
    locality = models.ForeignKey(
        "locations.Locality",
        on_delete=models.PROTECT,
        related_name="rehabilitation_centers",
        verbose_name="Населенный пункт",
    )
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("name", "locality"), name="unique_rehab_center_in_locality"
            )
        ]
        verbose_name = "Реабилитационный центр"
        verbose_name_plural = "Реабилитационные центры"

    def __str__(self):
        return f"{self.name} — {self.locality.name}"


class RehabilitationEpisode(models.Model):
    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="rehabilitation_episodes",
        verbose_name="Пациент",
    )
    center = models.ForeignKey(
        RehabilitationCenter,
        on_delete=models.PROTECT,
        related_name="episodes",
        verbose_name="Центр",
    )
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания", blank=True, null=True)
    outcome = models.CharField("Результат", max_length=255, blank=True)
    note = models.TextField("Примечание", blank=True)

    class Meta:
        ordering = ("-start_date",)
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=models.F("start_date")),
                name="rehabilitation_valid_dates",
            )
        ]
        verbose_name = "Курс реабилитации"
        verbose_name_plural = "Курсы реабилитации"

    def __str__(self):
        return f"{self.patient} — {self.center} ({self.start_date})"


class VosoritideCourse(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Запланирован"
        ACTIVE = "active", "Активный"
        COMPLETED = "completed", "Завершен"
        CANCELLED = "cancelled", "Отменен"

    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="vosoritide_courses",
        verbose_name="Пациент",
    )
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания", blank=True, null=True)
    status = models.CharField("Статус", max_length=20, choices=Status.choices)
    reason_end = models.CharField("Причина окончания", max_length=255, blank=True)

    class Meta:
        ordering = ("-start_date",)
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=models.F("start_date")),
                name="vosoritide_valid_dates",
            )
        ]
        verbose_name = "Курс восоритида"
        verbose_name_plural = "Курсы восоритида"

    def __str__(self):
        return f"{self.patient} — {self.get_status_display()}"


class Measurement(models.Model):
    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="measurements",
        verbose_name="Пациент",
    )
    course = models.ForeignKey(
        VosoritideCourse,
        on_delete=models.SET_NULL,
        related_name="measurements",
        verbose_name="Курс восоритида",
        blank=True,
        null=True,
    )
    measured_at = models.DateField("Дата измерения")
    height_cm = models.DecimalField(
        "Рост, см", max_digits=5, decimal_places=2, validators=(MinValueValidator(0.01),)
    )
    weight_kg = models.DecimalField(
        "Вес, кг",
        max_digits=6,
        decimal_places=2,
        validators=(MinValueValidator(0.01),),
        blank=True,
        null=True,
    )
    note = models.TextField("Примечание", blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="measurements",
        verbose_name="Автор",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ("-measured_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("patient", "measured_at"), name="unique_patient_measurement_per_date"
            )
        ]
        verbose_name = "Измерение"
        verbose_name_plural = "Измерения"

    def __str__(self):
        return f"{self.patient}: {self.height_cm} см ({self.measured_at})"


class ClinicalVisit(models.Model):
    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="clinical_visits",
        verbose_name="Пациент",
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="clinical_visits",
        verbose_name="Врач",
    )
    organization = models.ForeignKey(
        "organizations.MedicalOrganization",
        on_delete=models.PROTECT,
        related_name="clinical_visits",
        verbose_name="Организация",
    )
    occurred_at = models.DateTimeField("Дата и время осмотра")
    reason = models.CharField("Причина обращения", max_length=255, blank=True)
    conclusion = models.TextField("Заключение")

    class Meta:
        ordering = ("-occurred_at",)
        verbose_name = "Осмотр"
        verbose_name_plural = "Осмотры"

    def __str__(self):
        return f"{self.patient} — {self.occurred_at:%d.%m.%Y}"


class GeneticTest(models.Model):
    class ResultStatus(models.TextChoices):
        PENDING = "pending", "Ожидается"
        POSITIVE = "positive", "Положительный"
        NEGATIVE = "negative", "Отрицательный"
        INCONCLUSIVE = "inconclusive", "Неопределенный"

    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="genetic_tests",
        verbose_name="Пациент",
    )
    ordered_at = models.DateField("Дата назначения", blank=True, null=True)
    performed_at = models.DateField("Дата выполнения", blank=True, null=True)
    laboratory = models.CharField("Лаборатория", max_length=255, blank=True)
    result_status = models.CharField("Результат", max_length=20, choices=ResultStatus.choices)
    conclusion = models.TextField("Заключение", blank=True)

    class Meta:
        ordering = ("-performed_at", "-ordered_at")
        verbose_name = "Генетический анализ"
        verbose_name_plural = "Генетические анализы"

    def __str__(self):
        return f"{self.patient} — {self.get_result_status_display()}"


class DisabilityRecord(models.Model):
    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="disability_records",
        verbose_name="Пациент",
    )
    is_confirmed = models.BooleanField("Инвалидность подтверждена")
    category = models.CharField("Категория", max_length=100, blank=True)
    valid_from = models.DateField("Действует с")
    valid_until = models.DateField("Действует до", blank=True, null=True)

    class Meta:
        ordering = ("-valid_from",)
        constraints = [
            models.CheckConstraint(
                condition=Q(valid_until__isnull=True) | Q(valid_until__gte=models.F("valid_from")),
                name="disability_valid_dates",
            )
        ]
        verbose_name = "Статус инвалидности"
        verbose_name_plural = "Статусы инвалидности"

    def __str__(self):
        return f"{self.patient} — {'подтверждена' if self.is_confirmed else 'не подтверждена'}"
