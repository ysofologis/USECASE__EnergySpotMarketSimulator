# analytics/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from energysimulator.admin import energy_admin_site
from .models import PlayerBadge, LeaderboardSnapshot, Notification, NotificationType


@admin.register(PlayerBadge, site=energy_admin_site)
class PlayerBadgeAdmin(admin.ModelAdmin):
    list_display = (
        "player_link",
        "badge",
        "session_link",
        "awarded_automatically",
        "awarded_at",
    )
    list_filter = ("badge", "awarded_at", "session")
    search_fields = ("player__email", "session__title")
    readonly_fields = ("player", "badge", "session", "awarded_automatically", "awarded_at")
    list_per_page = 50
    actions = ["force_award_badge"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Player")
    def player_link(self, obj):
        url = reverse("admin:accounts_user_change", args=[obj.player.pk])
        return format_html('<a href="{}">{}</a>', url, obj.player.email)

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)

    @admin.action(description="Force award badge to selected players")
    def force_award_badge(self, request, queryset):
        # Simplified: mark as manually awarded
        updated = queryset.update(awarded_automatically=False)
        self.message_user(request, f"{updated} badges marked as manually awarded.")


@admin.register(LeaderboardSnapshot, site=energy_admin_site)
class LeaderboardSnapshotAdmin(admin.ModelAdmin):
    list_display = (
        "session_link",
        "period",
        "snapshot_date",
        "created_at",
    )
    list_filter = ("period", "snapshot_date")
    search_fields = ("session__title",)
    readonly_fields = ("session", "period", "snapshot_date", "data", "created_at")
    list_per_page = 50
    list_select_related = ("session",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Session")
    def session_link(self, obj):
        url = reverse("admin:market_marketsession_change", args=[obj.session.pk])
        return format_html('<a href="{}">{}</a>', url, obj.session.title)


@admin.register(Notification, site=energy_admin_site)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "recipient_link",
        "notification_type",
        "title",
        "is_read",
        "created_at",
    )
    list_filter = ("notification_type", "is_read", "created_at")
    search_fields = ("recipient__email", "title", "body")
    list_per_page = 50
    actions = ["mark_as_read_selected", "mark_as_unread_selected"]
    list_select_related = ("recipient",)

    @admin.display(description="Recipient")
    def recipient_link(self, obj):
        url = reverse("admin:accounts_user_change", args=[obj.recipient.pk])
        return format_html('<a href="{}">{}</a>', url, obj.recipient.email)

    @admin.action(description="Mark selected as read")
    def mark_as_read_selected(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f"{updated} notifications marked as read.")

    @admin.action(description="Mark selected as unread")
    def mark_as_unread_selected(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f"{updated} notifications marked as unread.")
