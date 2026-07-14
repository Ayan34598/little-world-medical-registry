from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "patient", "kind", "scan_status", "uploaded_at")
    list_filter = ("kind", "scan_status", "uploaded_at")
    search_fields = ("title", "patient__last_name", "patient__iin", "sha256")
    autocomplete_fields = ("patient", "uploaded_by")
    readonly_fields = ("original_name", "mime_type", "size", "sha256", "uploaded_at")
