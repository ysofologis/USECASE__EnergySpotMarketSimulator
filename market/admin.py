# market/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from energysimulator.admin import energy_admin_site
from .models import MarketSession, DemandCurve, SessionState


class DemandCurveInline(admin.TabularInline):
    model = DemandCurve
    extra = 0
    fields = ("hour", "demand_mw")
    readonly_fields = ()
    max_num = 24
    min_num = 24
    can_delete = False
    verbose_name = "Hourly Demand"
    verbose_name_plural = "Demand Curve (24h)"


@admin.register(MarketSession, site=energy_admin_site)
class MarketSessionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "date",
        "state",
        "participant_count",
        "demand_total",
        "created_by",
        "created_at",
    )
    list_filter = ("state", "date", "created_by", "market_type")
    search_fields = ("title", "description")
    readonly_fields = ("clearing_price_avg", "total_dispatch_mw", "created_at", "updated_at")
    inlines = [DemandCurveInline]
    list_per_page = 50
    date_hierarchy = "created_at"
    actions = [
        "open_bidding_selected",
        "close_bidding_selected",
        "run_clearing_selected",
        "settle_selected",
    ]

    @admin.display(description="Participants")
    def participant_count(self, obj):
        return obj.participant_count()

    @admin.action(description="Open bidding for selected sessions")
    def open_bidding_selected(self, request, queryset):
        updated = queryset.filter(state=SessionState.DRAFT).update(state=SessionState.BIDDING)
        self.message_user(request, f"{updated} sessions moved to BIDDING.")

    @admin.action(description="Close bidding for selected sessions")
    def close_bidding_selected(self, request, queryset):
        updated = queryset.filter(state=SessionState.BIDDING).update(state=SessionState.LOCKED)
        self.message_user(request, f"{updated} sessions moved to LOCKED.")

    @admin.action(description="Run clearing for selected sessions")
    def run_clearing_selected(self, request, queryset):
        # Placeholder for Celery task dispatch
        self.message_user(request, f"Clearing queued for {queryset.count()} sessions.")

    @admin.action(description="Settle selected sessions")
    def settle_selected(self, request, queryset):
        updated = queryset.filter(state=SessionState.CLEARED).update(state=SessionState.SETTLED)
        self.message_user(request, f"{updated} sessions settled.")

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("created_by").prefetch_related("demand_curve")

    def row_css_class(self, request, obj):
        if obj.state == SessionState.CLEARED:
            return "row-cleared"
        if obj.state == SessionState.BIDDING:
            return "row-bidding"
        return ""

    class Media:
        css = {"all": ("admin/css/energy_admin.css",)}