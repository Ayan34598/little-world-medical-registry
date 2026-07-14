from django.conf import settings
from django.db import models


class AuditEvent(models.Model):
    class Action(models.TextChoices):
        LOGIN = "login", "Вход"
        SEARCH = "search", "Поиск"
        VIEW = "view", "Просмотр"
        CREATE = "create", "Создание"
        UPDATE = "update", "Изменение"
        DOWNLOAD = "download", "Скачивание"
        EXPORT = "export", "Экспорт"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="audit_events",
        verbose_name="Пользователь",
        blank=True,
        null=True,
    )
    action = models.CharField("Действие", max_length=20, choices=Action.choices)
    patient = models.ForeignKey(
        "registry.Patient",
        on_delete=models.SET_NULL,
        related_name="audit_events",
        verbose_name="Пациент",
        blank=True,
        null=True,
    )
    path = models.CharField("Путь", max_length=500, blank=True)
    ip_address = models.GenericIPAddressField("IP-адрес", blank=True, null=True)
    metadata = models.JSONField("Метаданные", default=dict, blank=True)
    created_at = models.DateTimeField("Время", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("patient", "created_at"), name="audit_patient_time_idx"),
            models.Index(fields=("actor", "created_at"), name="audit_actor_time_idx"),
        ]
        verbose_name = "Событие аудита"
        verbose_name_plural = "События аудита"

    def __str__(self):
        return f"{self.created_at:%d.%m.%Y %H:%M} — {self.get_action_display()}"


def record_event(request, action, patient=None, metadata=None):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    ip_address = forwarded_for.split(",", 1)[0].strip() or request.META.get("REMOTE_ADDR")
    return AuditEvent.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action,
        patient=patient,
        path=request.path[:500],
        ip_address=ip_address,
        metadata=metadata or {},
    )
