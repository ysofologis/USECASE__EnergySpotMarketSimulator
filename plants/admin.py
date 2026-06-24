# plants/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from energysimulator.admin import energy_admin_site
from .models import PowerPlant, CapacityFactorCurve, PlantType


class CapacityFactorCurveInline(admin.TabularInline):
    model = CapacityFactorCurve
    extra = 0
    fields = ("hour", "factor")
    max_num = 24
    min_num = 24
    can_delete = False
    verbose_name = "Hourly Capacity Factor"
    verbose_name_plural = "Capacity Factor Curve (24h)"


@admin.register(PowerPlant, site=energy_admin_site)
class PowerPlantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner_link",
        "plant_type",
        "capacity_mw",
        "marginal_cost",
        "is_active",
    )
    list_filter = ("plant_type", "is_active", "owner")
    search_fields = ("name", "owner__username", "owner__email")
    readonly_fields = ("created_at", "avg_bid_price_historical")
    inlines = [CapacityFactorCurveInline]
    list_per_page = 50
    actions = ["bulk_activate_plants", "bulk_deactivate_plants"]

    @admin.display(description="Owner")
    def owner_link(self, obj):
        url = reverse("admin:accounts_user_change", args=[obj.owner.pk])
        return format_html('<a href="{}">{}</a>', url, obj.owner.email)

    @admin.action(description="Activate selected plants")
    def bulk_activate_plants(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} plants activated.")

    @admin.action(description="Deactivate selected plants")
    def bulk_deactivate_plants(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} plants deactivated.")

    def get_inlines(self, request, obj):
        # Only show capacity factor curve for wind/solar
        if obj and obj.plant_type in [PlantType.WIND, PlantType.SOLAR]:
            return [CapacityFactorCurveInline]
        return []

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.pk:
            readonly.append("plant_type")
        return readonly