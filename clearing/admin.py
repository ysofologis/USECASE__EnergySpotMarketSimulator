# clearing/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from energysimulator.admin import energy_admin_site
from .models import ClearingResult, PlayerPortfolio, Settlement


@admin.register(ClearingResult, site=energy_admin_site)
class ClearingResultAdmin(admin.ModelAdmin):
    list_display = (
        "session_link",
        "hour",
        "demand_mw",
        "supply_mw",
        "clearing_price",
        "marginal_plant_link",
        "is_supply_shortage",
        "created_at",
    )
    list_filter = ("session", "hour", "is_supply_shortage")
    readonly_fields = [f.name for f in ClearingResult._meta.fields]
    list_per_page = 50
    date_hierarchy = "created_at"
    list_select_related = ("session", "marginal_plant")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)

    @admin.display(description="Marginal Plant")
    def marginal_plant_link(self, obj):
        if obj.marginal_plant:
            url = reverse("admin:plants_powerplant_change", args=[obj.marginal_plant.pk])
            return format_html('<a href="{}">{}</a>', url, obj.marginal_plant.name)
        return "-"


@admin.register(PlayerPortfolio, site=energy_admin_site)
class PlayerPortfolioAdmin(admin.ModelAdmin):
    list_display = (
        "player_link",
        "session_link",
        "total_revenue",
        "total_generation_mwh",
        "pnl",
        "rank",
        "cleared",
    )
    list_filter = ("session", "cleared")
    search_fields = ("player__email", "session__title")
    readonly_fields = ("total_revenue", "total_generation_mwh", "pnl", "rank", "cleared")
    list_per_page = 50
    list_select_related = ("player", "session")
    actions = ["recalculate_portfolio_selected"]

    @admin.display(description="Player")
    def player_link(self, obj):
        url = reverse("admin:accounts_user_change", args=[obj.player.pk])
        return format_html('<a href="{}">{}</a>', url, obj.player.email)

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)

    @admin.action(description="Recalculate P&L for selected portfolios")
    def recalculate_portfolio_selected(self, request, queryset):
        # Placeholder for recalculation logic
        self.message_user(request, f"P&L recalculation queued for {queryset.count()} portfolios.")


@admin.register(Settlement, site=energy_admin_site)
class SettlementAdmin(admin.ModelAdmin):
    list_display = (
        "session_link",
        "settled_at",
        "settlement_method",
        "total_pnl",
    )
    list_filter = ("settlement_method", "settled_at")
    search_fields = ("session__title",)
    readonly_fields = ("session", "settled_at", "settlement_method", "total_pnl")
    list_per_page = 50
    list_select_related = ("session",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)
