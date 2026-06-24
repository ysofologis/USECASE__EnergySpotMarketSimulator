# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from energysimulator.admin import energy_admin_site
from .models import User, PlayerProfile, UserType


class PlayerProfileInline(admin.TabularInline):
    model = PlayerProfile
    extra = 0
    fields = ("preferred_display_name", "bio", "timezone", "total_pnl", "sessions_played")
    readonly_fields = ("total_pnl", "sessions_played")


@admin.register(User, site=energy_admin_site)
class UserAdmin(BaseUserAdmin):
    inlines = [PlayerProfileInline]
    list_display = (
        "email",
        "username",
        "user_type",
        "is_verified",
        "player_profile_link",
        "date_joined",
    )
    list_filter = ("user_type", "is_verified", "date_joined")
    search_fields = ("email", "username", "first_name", "last_name")
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "user_type", "is_verified")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "user_type"),
        }),
    )

    @admin.display(description="Profile")
    def player_profile_link(self, obj):
        if hasattr(obj, "profile"):
            url = reverse("admin:accounts_playerprofile_change", args=[obj.profile.pk])
            return format_html('<a href="{}">View Profile</a>', url)
        return "-"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_sessions_played=Count("profile__sessions_played"))

    def get_readonly_fields(self, request, obj=None):
        if request.user.user_type == UserType.OBSERVER:
            return [f.name for f in self.model._meta.fields]
        return super().get_readonly_fields(request, obj)


@admin.register(PlayerProfile, site=energy_admin_site)
class PlayerProfileAdmin(admin.ModelAdmin):
    list_display = ("user_email", "preferred_display_name", "total_pnl", "sessions_played")
    search_fields = ("user__email", "preferred_display_name")
    readonly_fields = ("total_pnl", "sessions_played")

    @admin.display(description="User Email")
    def user_email(self, obj):
        return obj.user.email