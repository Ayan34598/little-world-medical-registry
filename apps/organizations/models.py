from django.db import models


class Specialty(models.Model):
    name = models.CharField("Название", max_length=150, unique=True)
    code = models.CharField("Код", max_length=30, unique=True, blank=True, null=True)
    is_active = models.BooleanField("Активна", default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Специальность"
        verbose_name_plural = "Специальности"

    def __str__(self):
        return self.name


class MedicalOrganization(models.Model):
    name = models.CharField("Название", max_length=255)
    locality = models.ForeignKey(
        "locations.Locality",
        on_delete=models.PROTECT,
        related_name="medical_organizations",
        verbose_name="Населенный пункт",
    )
    address = models.CharField("Адрес", max_length=255, blank=True)
    is_active = models.BooleanField("Активна", default=True)

    class Meta:
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("name", "locality"), name="unique_organization_in_locality"
            )
        ]
        verbose_name = "Медицинская организация"
        verbose_name_plural = "Медицинские организации"

    def __str__(self):
        return f"{self.name} — {self.locality.name}"
