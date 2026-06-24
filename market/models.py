# market/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class MarketType(models.TextChoices):
    DAY_AHEAD = "DAY_AHEAD", _("Day-Ahead")
    INTRADAY = "INTRADAY", _("Intraday")


class SessionState(models.TextChoices):
    DRAFT = "DRAFT", _("Draft")
    BIDDING = "BIDDING", _("Bidding Open")
    LOCKED = "LOCKED", _("Bidding Locked")
    CLEARED = "CLEARED", _("Cleared")
    SETTLED = "SETTLED", _("Settled")
    ARCHIVED = "ARCHIVED", _("Archived")


class MarketSession(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date = models.DateField()
    market_type = models.CharField(
        max_length=20,
        choices=MarketType.choices,
        default=MarketType.DAY_AHEAD,
    )
    state = models.CharField(
        max_length=20,
        choices=SessionState.choices,
        default=SessionState.DRAFT,
    )
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_sessions",
    )
    clearing_price_avg = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    total_dispatch_mw = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    demand_total = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [
            models.Index(fields=["date", "state"]),
            models.Index(fields=["created_by"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.date})"

    def participant_count(self):
        return self.bids.values_list("plant__owner", flat=True).distinct().count()


class DemandCurve(models.Model):
    session = models.ForeignKey(
        MarketSession, on_delete=models.CASCADE, related_name="demand_curve"
    )
    hour = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(23)]
    )
    demand_mw = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("session", "hour")
        ordering = ["hour"]

    def __str__(self):
        return f"{self.session.title} H{self.hour:02d}: {self.demand_mw} MW"