from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField("Электронная почта", unique=True, blank=True, null=True)
    phone = models.CharField("Телефон", max_length=32, blank=True)

    class Meta:
        verbose_name = "Учетная запись"
        verbose_name_plural = "Учетные записи"

    def __str__(self):
        return self.get_full_name() or self.username


class StaffProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="staff_profile",
        verbose_name="Сотрудник",
    )
    organization = models.ForeignKey(
        "organizations.MedicalOrganization",
        on_delete=models.PROTECT,
        related_name="staff_members",
        verbose_name="Организация",
        blank=True,
        null=True,
    )
    specialty = models.ForeignKey(
        "organizations.Specialty",
        on_delete=models.PROTECT,
        related_name="staff_members",
        verbose_name="Специальность",
        blank=True,
        null=True,
    )
    position = models.CharField("Должность", max_length=150, blank=True)
    is_verified = models.BooleanField("Доступ подтвержден", default=False)

    class Meta:
        verbose_name = "Профиль сотрудника"
        verbose_name_plural = "Профили сотрудников"

    def __str__(self):
        return str(self.user)
