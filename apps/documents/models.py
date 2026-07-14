import uuid
from pathlib import Path

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models


def private_document_path(instance, filename):
    extension = Path(filename).suffix.lower()
    return f"patients/{instance.patient_id}/{uuid.uuid4().hex}{extension}"


class Document(models.Model):
    class Kind(models.TextChoices):
        CONSENT = "consent", "Согласие"
        GENETIC_TEST = "genetic_test", "Генетический анализ"
        DISABILITY = "disability", "Подтверждение инвалидности"
        MEDICAL = "medical", "Медицинский документ"
        OTHER = "other", "Другой документ"

    class ScanStatus(models.TextChoices):
        PENDING = "pending", "Ожидает проверки"
        CLEAN = "clean", "Безопасен"
        REJECTED = "rejected", "Отклонен"

    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.CASCADE,
        related_name="documents",
        verbose_name="Пациент",
    )
    kind = models.CharField("Тип документа", max_length=30, choices=Kind.choices)
    title = models.CharField("Название", max_length=255)
    file = models.FileField(
        "Файл",
        upload_to=private_document_path,
        validators=(FileExtensionValidator(("pdf", "png", "jpg", "jpeg")),),
    )
    original_name = models.CharField("Исходное имя", max_length=255, blank=True)
    mime_type = models.CharField("MIME-тип", max_length=100, blank=True)
    size = models.PositiveBigIntegerField("Размер", default=0)
    sha256 = models.CharField("SHA-256", max_length=64, blank=True)
    scan_status = models.CharField(
        "Проверка", max_length=20, choices=ScanStatus.choices, default=ScanStatus.PENDING
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="uploaded_documents",
        verbose_name="Загрузил",
    )
    uploaded_at = models.DateTimeField("Загружен", auto_now_add=True)

    class Meta:
        ordering = ("-uploaded_at",)
        verbose_name = "Документ"
        verbose_name_plural = "Документы"

    def __str__(self):
        return f"{self.patient}: {self.title}"
