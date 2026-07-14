from django.contrib import admin

from apps.documents.models import Document
from apps.medical_records.models import (
    DisabilityRecord,
    GeneticTest,
    Measurement,
    PatientDiagnosis,
    RehabilitationEpisode,
    VosoritideCourse,
)

from .models import GuardianRelation, Patient, PatientAccountLink, PatientAssignment


class GuardianInline(admin.TabularInline):
    model = GuardianRelation
    extra = 0
    autocomplete_fields = ("guardian",)


class AssignmentInline(admin.TabularInline):
    model = PatientAssignment
    extra = 0
    autocomplete_fields = ("staff_user",)


class DiagnosisInline(admin.TabularInline):
    model = PatientDiagnosis
    extra = 0
    autocomplete_fields = ("diagnosis", "author")


class MeasurementInline(admin.TabularInline):
    model = Measurement
    extra = 0
    autocomplete_fields = ("course", "author")


class RehabilitationInline(admin.TabularInline):
    model = RehabilitationEpisode
    extra = 0
    autocomplete_fields = ("center",)


class VosoritideInline(admin.TabularInline):
    model = VosoritideCourse
    extra = 0


class GeneticTestInline(admin.TabularInline):
    model = GeneticTest
    extra = 0


class DisabilityInline(admin.TabularInline):
    model = DisabilityRecord
    extra = 0


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    fields = ("kind", "title", "file", "scan_status", "uploaded_by")
    autocomplete_fields = ("uploaded_by",)


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "full_name_admin",
        "masked_iin_admin",
        "date_of_birth",
        "gender",
        "locality",
        "status",
    )
    list_filter = ("status", "gender", "locality__district__region", "organization")
    list_select_related = (
        "locality",
        "locality__district",
        "locality__district__region",
        "organization",
    )
    search_fields = ("last_name", "first_name", "middle_name", "iin", "phone", "email")
    autocomplete_fields = ("locality", "organization", "created_by")
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("last_name", "first_name")
    inlines = (
        GuardianInline,
        AssignmentInline,
        DiagnosisInline,
        MeasurementInline,
        RehabilitationInline,
        VosoritideInline,
        GeneticTestInline,
        DisabilityInline,
        DocumentInline,
    )

    @admin.display(description="ФИО", ordering="last_name")
    def full_name_admin(self, obj):
        return obj.full_name

    @admin.display(description="ИИН")
    def masked_iin_admin(self, obj):
        return obj.masked_iin


@admin.register(PatientAccountLink)
class PatientAccountLinkAdmin(admin.ModelAdmin):
    list_display = ("patient", "user", "verified_at")
    autocomplete_fields = ("patient", "user")
    search_fields = ("patient__last_name", "patient__iin", "user__username")


@admin.register(GuardianRelation)
class GuardianRelationAdmin(admin.ModelAdmin):
    list_display = ("guardian", "patient", "relationship", "is_verified", "valid_until")
    list_filter = ("relationship", "is_verified")
    autocomplete_fields = ("patient", "guardian")
    search_fields = ("patient__last_name", "patient__iin", "guardian__last_name")


@admin.register(PatientAssignment)
class PatientAssignmentAdmin(admin.ModelAdmin):
    list_display = ("staff_user", "patient", "valid_from", "valid_until")
    autocomplete_fields = ("patient", "staff_user")
    search_fields = ("patient__last_name", "patient__iin", "staff_user__last_name")
