from django.contrib import admin

from .models import (
    ClinicalVisit,
    Diagnosis,
    DisabilityRecord,
    GeneticTest,
    Measurement,
    PatientDiagnosis,
    RehabilitationCenter,
    RehabilitationEpisode,
    VosoritideCourse,
)


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")


@admin.register(RehabilitationCenter)
class RehabilitationCenterAdmin(admin.ModelAdmin):
    list_display = ("name", "locality", "is_active")
    list_filter = ("is_active", "locality__district__region")
    search_fields = ("name", "locality__name", "locality__district__region__name")
    autocomplete_fields = ("locality",)


class PatientRelatedAdmin(admin.ModelAdmin):
    autocomplete_fields = ("patient",)
    search_fields = ("patient__last_name", "patient__first_name", "patient__iin")


@admin.register(PatientDiagnosis)
class PatientDiagnosisAdmin(PatientRelatedAdmin):
    list_display = ("patient", "diagnosis", "diagnosed_at", "status")
    list_filter = ("status", "diagnosis")
    autocomplete_fields = ("patient", "diagnosis", "author")


@admin.register(RehabilitationEpisode)
class RehabilitationEpisodeAdmin(PatientRelatedAdmin):
    list_display = ("patient", "center", "start_date", "end_date")
    autocomplete_fields = ("patient", "center")


@admin.register(VosoritideCourse)
class VosoritideCourseAdmin(PatientRelatedAdmin):
    list_display = ("patient", "start_date", "end_date", "status")
    list_filter = ("status",)


@admin.register(Measurement)
class MeasurementAdmin(PatientRelatedAdmin):
    list_display = ("patient", "measured_at", "height_cm", "weight_kg")
    autocomplete_fields = ("patient", "course", "author")


@admin.register(ClinicalVisit)
class ClinicalVisitAdmin(PatientRelatedAdmin):
    list_display = ("patient", "doctor", "organization", "occurred_at")
    autocomplete_fields = ("patient", "doctor", "organization")


@admin.register(GeneticTest)
class GeneticTestAdmin(PatientRelatedAdmin):
    list_display = ("patient", "performed_at", "laboratory", "result_status")
    list_filter = ("result_status",)


@admin.register(DisabilityRecord)
class DisabilityRecordAdmin(PatientRelatedAdmin):
    list_display = ("patient", "is_confirmed", "category", "valid_from", "valid_until")
    list_filter = ("is_confirmed",)
