# bids/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from energysimulator.admin import energy_admin_site
from .models import Bid, BidRevision, BlockBid, BidStatus


class BidRevisionInline(admin.TabularInline):
    model = BidRevision
    extra = 0
    readonly_fields = (
        "revision_number",
        "previous_price",
        "new_price",
        "previous_volume",
        "new_volume",
        "revised_by",
        "revised_at",
    )
    can_delete = False
    max_num = 0  # read-only inline


@admin.register(Bid, site=energy_admin_site)
class BidAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "plant_link",
        "session_link",
        "hour",
        "price",
        "volume",
        "is_current",
        "is_dispatched",
        "dispatched_price",
        "status",
        "created_at",
    )
    list_filter = (
        "session__state",
        "is_current",
        "is_dispatched",
        "session",
        "plant__plant_type",
        "created_at",
    )
    search_fields = ("plant__name", "plant__owner__username", "session__title")
    readonly_fields = (
        "clearing_price",
        "is_dispatched",
        "dispatched_volume",
        "created_at",
        "updated_at",
    )
    inlines = [BidRevisionInline]
    list_per_page = 50
    date_hierarchy = "created_at"
    list_select_related = ("plant__owner", "session")
    actions = ["export_bids_csv", "export_session_bids_csv"]

    @admin.display(description="Plant")
    def plant_link(self, obj):
        url = reverse("admin:plants_powerplant_change", args=[obj.plant.pk])
        return format_html('<a href="{}">{}</a>', url, obj.plant.name)

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)

    @admin.action(description="Export selected bids as CSV")
    def export_bids_csv(self, request, queryset):
        import csv
        from django.http import HttpResponse

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="bids.csv"'
        writer = csv.writer(response)
        writer.writerow(["ID", "Plant", "Session", "Hour", "Price", "Volume", "Status"])
        for bid in queryset:
            writer.writerow([
                bid.id, bid.plant.name, bid.session.title,
                bid.hour, bid.price, bid.volume, bid.status
            ])
        return response

    @admin.action(description="Export session bids as CSV")
    def export_session_bids_csv(self, request, queryset):
        # Simplified: export all bids for the first selected session
        session = queryset.first().session if queryset.exists() else None
        if not session:
            self.message_user(request, "No bids selected.")
            return
        qs = Bid.objects.filter(session=session).select_related("plant__owner", "session")
        return self.export_bids_csv(request, qs)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.session.state not in ["DRAFT", "BIDDING"]:
            readonly.extend([f.name for f in self.model._meta.fields if f.name not in readonly])
        return readonly


@admin.register(BidRevision, site=energy_admin_site)
class BidRevisionAdmin(admin.ModelAdmin):
    list_display = (
        "bid_link",
        "revision_number",
        "previous_price",
        "new_price",
        "previous_volume",
        "new_volume",
        "revised_by",
        "revised_at",
    )
    search_fields = ("bid__plant__name", "bid__session__title")
    list_select_related = ("bid", "revised_by")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Bid")
    def bid_link(self, obj):
        url = reverse("admin:bids_bid_change", args=[obj.bid.pk])
        return format_html('<a href="{}">Bid #{}</a>', url, obj.bid_id)


@admin.register(BlockBid, site=energy_admin_site)
class BlockBidAdmin(admin.ModelAdmin):
    list_display = (
        "plant_link",
        "session_link",
        "start_hour",
        "end_hour",
        "price",
        "volume",
        "is_accepted",
    )
    list_filter = ("session", "is_accepted")
    search_fields = ("plant__name", "session__title")
    list_select_related = ("plant", "session")

    @admin.display(description="Plant")
    def plant_link(self, obj):
        url = reverse("admin:plants_powerplant_change", args=[obj.plant.pk])
        return format_html('<a href="{}">{}</a>', url, obj.plant.name)

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.session.state not in ["DRAFT", "BIDDING"]:
            readonly.extend([f.name for f in self.model._meta.fields if f.name not in readonly])
        return readonly
