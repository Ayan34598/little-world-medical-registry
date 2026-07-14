from django.contrib import admin

from .models import MedicalOrganization, Specialty


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")


@admin.register(MedicalOrganization)
class MedicalOrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "locality", "is_active")
    list_filter = ("is_active", "locality__district__region")
    list_select_related = ("locality", "locality__district", "locality__district__region")
    search_fields = (
        "name",
        "address",
        "locality__name",
        "locality__district__name",
        "locality__district__region__name",
    )
    autocomplete_fields = ("locality",)
