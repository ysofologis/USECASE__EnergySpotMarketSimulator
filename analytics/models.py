# analytics/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _


class Badge(models.TextChoices):
    FIRST_BID = "FIRST_BID", _("First Bid")
    TOP_TRADER = "TOP_TRADER", _("Top Trader")
    GREEN_PLAYER = "GREEN_PLAYER", _("Green Player")
    RISK_TAKER = "RISK_TAKER", _("Risk Taker")
    CONSISTENT = "CONSISTENT", _("Consistent")


class PlayerBadge(models.Model):
    player = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="badges",
    )
    badge = models.CharField(max_length=30, choices=Badge.choices)
    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="awarded_badges",
    )
    awarded_automatically = models.BooleanField(default=True)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-awarded_at"]
        unique_together = ("player", "badge", "session")

    def __str__(self):
        return f"{self.player.email} — {self.get_badge_display()}"


class LeaderboardSnapshot(models.Model):
    class Period(models.TextChoices):
        DAILY = "DAILY", _("Daily")
        WEEKLY = "WEEKLY", _("Weekly")

    session = models.ForeignKey(
        "market.MarketSession",
        on_delete=models.CASCADE,
        related_name="leaderboard_snapshots",
    )
    period = models.CharField(max_length=10, choices=Period.choices)
    snapshot_date = models.DateField()
    data = models.JSONField(
        help_text="Ranked list of players with P&L and portfolio stats."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-snapshot_date", "period"]
        indexes = [
            models.Index(fields=["session", "period", "snapshot_date"]),
        ]

    def __str__(self):
        return f"{self.session.title} — {self.period} ({self.snapshot_date})"


class NotificationType(models.TextChoices):
    SESSION_OPENED = "SESSION_OPENED", _("Session Opened")
    BID_ACCEPTED = "BID_ACCEPTED", _("Bid Accepted")
    BID_REJECTED = "BID_REJECTED", _("Bid Rejected")
    BADGE_AWARDED = "BADGE_AWARDED", _("Badge Awarded")
    SETTLEMENT_READY = "SETTLEMENT_READY", _("Settlement Ready")
    SYSTEM = "SYSTEM", _("System")


class Notification(models.Model):
    recipient = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(max_length=30, choices=NotificationType.choices)
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
        ]

    def __str__(self):
        return f"{self.recipient.email}: {self.title}"