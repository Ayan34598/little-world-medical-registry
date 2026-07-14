from django.contrib import admin

from .models import District, Locality, Region


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")
    ordering = ("name",)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "code")
    list_filter = ("region",)
    list_select_related = ("region",)
    search_fields = ("name", "region__name", "code")
    autocomplete_fields = ("region",)
    ordering = ("region__name", "name")


@admin.register(Locality)
class LocalityAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "district", "region_name")
    list_filter = ("kind", "district__region")
    list_select_related = ("district", "district__region")
    search_fields = ("name", "district__name", "district__region__name", "code")
    autocomplete_fields = ("district",)
    ordering = ("district__region__name", "district__name", "name")

    @admin.display(description="Область", ordering="district__region__name")
    def region_name(self, obj):
        return obj.district.region.name
