from django.db import models


class Region(models.Model):
    name = models.CharField("Название области", max_length=100, unique=True)
    code = models.CharField("Код", max_length=20, unique=True, blank=True, null=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Область"
        verbose_name_plural = "Области"

    def __str__(self):
        return self.name


class District(models.Model):
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name="districts",
        verbose_name="Область",
    )
    name = models.CharField("Название района", max_length=100)
    code = models.CharField("Код", max_length=20, unique=True, blank=True, null=True)

    class Meta:
        ordering = ("region__name", "name")
        constraints = [
            models.UniqueConstraint(fields=("region", "name"), name="unique_district_in_region")
        ]
        verbose_name = "Район"
        verbose_name_plural = "Районы"

    def __str__(self):
        return f"{self.region.name}, {self.name}"


class Locality(models.Model):
    class Kind(models.TextChoices):
        CITY = "city", "Город"
        VILLAGE = "village", "Село"
        SETTLEMENT = "settlement", "Поселок"

    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name="localities",
        verbose_name="Район",
    )
    name = models.CharField("Название населенного пункта", max_length=100)
    kind = models.CharField("Тип", max_length=20, choices=Kind.choices, default=Kind.CITY)
    code = models.CharField("Код", max_length=20, unique=True, blank=True, null=True)

    class Meta:
        ordering = ("district__region__name", "district__name", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("district", "name", "kind"), name="unique_locality_in_district"
            )
        ]
        indexes = [models.Index(fields=("name",), name="locality_name_idx")]
        verbose_name = "Населенный пункт"
        verbose_name_plural = "Населенные пункты"

    def __str__(self):
        return f"{self.district.region.name} → {self.district.name} → {self.name}"
