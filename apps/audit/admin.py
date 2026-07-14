from django.contrib import admin

from .models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "patient", "ip_address")
    list_filter = ("action", "created_at")
    search_fields = ("actor__username", "actor__last_name", "patient__last_name", "path")
    autocomplete_fields = ("actor", "patient")
    readonly_fields = (
        "actor",
        "action",
        "patient",
        "path",
        "ip_address",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
